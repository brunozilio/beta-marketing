// ADS PRO v3 builder: reads <tag>/job.json (design3.py) and builds the reel INTO THE PROJECT THAT IS OPEN (no new project,
// no render): plate segments + b-roll as 3D layers, one camera per scene with baked keys, 3D texts whose words enter
// exactly when spoken (expression selector on the aligned word times), the user's exit preset "TXT IN.OUT Position
// Opacity" on texts that leave before their take, and every item filed in folders per reel.
// Run:  AfterFX (Beta).exe -s "var ADSPRO_TAG='r2'; $.evalFile(new File('.../build_ae3.jsx'))"
// Mac:  put "var ADSPRO_TAG='r2';" at the top of a copy (_run.jsx), then  osascript -e 'tell application "Adobe After Effects (Beta)" to DoScriptFile "/abs/path/_run.jsx"'
(function () {
    var TAG = (typeof ADSPRO_TAG === "undefined") ? "r2" : ADSPRO_TAG;
    var ROOT = (typeof ADSPRO_ROOT !== "undefined") ? ADSPRO_ROOT : (new File($.fileName)).parent.fsName.split(String.fromCharCode(92)).join("/") + "/work/";   // folder that holds <tag>/job.json
    var DIR = ROOT + TAG + "/";
    var LOG = Folder.temp.fsName.split(String.fromCharCode(92)).join("/") + "/lee_build.log";
    var EXIT_PRESET = new File(Folder.userData.fsName + "/Adobe/After Effects/User Presets/TXT IN.OUT Position Opacity.ffx");

    // ---- plugin / font safety: paid or missing things are replaced by AE built-ins and free fonts ----
    var SAFE = (typeof ADSPRO_SAFE !== "undefined") && ADSPRO_SAFE;      // force the no-paid-plugin build
    function hasEffect(mn) { try { for (var i = 0; i < app.effects.length; i++) if (app.effects[i].matchName == mn) return true; } catch (e) { } return false; }
    var HAS_DEEPGLOW = !SAFE && hasEffect("PEDG2");
    var HAS_PIXDITHER = !SAFE && hasEffect("WUNK PixDither");
    var FONT_FALLBACK = {   // licensed font -> free (Google Fonts) look-alike, then a system font
        "ArticulatCF-ExtraBold": ["Montserrat-ExtraBold", "Arial-Black"],
        "AwesomeSerif-BoldExtraTall": ["DMSerifDisplay-Regular", "Georgia-Bold"],
        "PPEditorialNew-Regular": ["PlayfairDisplay-Regular", "Georgia"],
        "PPEditorialNew-Italic": ["PlayfairDisplay-Italic", "Georgia-Italic"],
        "PlusJakartaSans-SemiBold": ["PlusJakartaSans-SemiBold", "Montserrat-SemiBold", "ArialMT"],
        "HelveticaNeue-Medium": ["Inter-Medium", "ArialMT"]
    };
    function fontOk(ps) { try { return app.fonts.getFontsByPostScriptName(ps).length > 0; } catch (e) { return true; } }
    function pickFont(ps) {
        if (fontOk(ps)) return ps;
        var c = FONT_FALLBACK[ps] || [];
        for (var i = 0; i < c.length; i++) if (fontOk(c[i])) { log("FONT fallback " + ps + " -> " + c[i]); return c[i]; }
        log("FONT fallback " + ps + " -> ArialMT"); return "ArialMT";
    }
    function log(s) { try { var f = new File(LOG); f.open("a"); f.writeln(String(s)); f.close(); } catch (x) { } }
    function hex(c) { return [parseInt(c.substr(1, 2), 16) / 255, parseInt(c.substr(3, 2), 16) / 255, parseInt(c.substr(5, 2), 16) / 255]; }
    function imp(path) { return app.project.importFile(new ImportOptions(new File(path))); }

    var jf = new File(DIR + "job.json"); jf.encoding = "UTF-8"; jf.open("r"); var job = eval("(" + jf.read() + ")"); jf.close();

    // ---------- folders ("media pool") ----------
    function folder(name, parent) {
        parent = parent || app.project.rootFolder;
        for (var i = 1; i <= parent.numItems; i++) {
            var it = parent.item(i);
            if (it instanceof FolderItem && it.name == name) return it;
        }
        var f = app.project.items.addFolder(name);
        f.parentFolder = parent;
        return f;
    }
    function reelFolders(name) {
        var top = folder(name);
        return { top: top, comp: folder("01 Comp", top), plate: folder("02 Footage - Talk", top),
                 broll: folder("03 Footage - B-roll", top), audio: folder("04 Audio", top), matte: folder("05 Mattes", top) };
    }
    // file every loose item of earlier builds (Reel 1 / Reel 3 ...) in its reel's folders
    function organize() {
        var items = [];
        for (var i = 1; i <= app.project.numItems; i++) items.push(app.project.item(i));
        for (var k = 0; k < items.length; k++) {
            var it = items[k];
            if (it instanceof FolderItem) continue;
            if (it.parentFolder != app.project.rootFolder) continue;
            if (it instanceof CompItem) {
                for (var t in names) if (it.name == names[t]) it.parentFolder = reelFolders(names[t]).comp;
                continue;
            }
            var path = "";
            try { path = it.file ? it.file.fsName.replace(/\\/g, "/") : ""; } catch (e) { }
            var m = path.match(/\/adspro\/(r\d)\//);
            if (!m || !names[m[1]]) continue;
            var F = reelFolders(names[m[1]]);
            if (/broll_/.test(it.name)) it.parentFolder = F.broll;
            else if (/mask_/.test(it.name)) it.parentFolder = F.matte;
            else if (/\.(wav|mp3)$/i.test(it.name)) it.parentFolder = F.audio;
            else it.parentFolder = F.plate;
        }
    }

    // ---------- keyframes ----------
    function setKeys(prop, keys, linear) {
        for (var j = 0; j < keys.length; j++) prop.setValueAtTime(keys[j].t, keys[j].v);
        for (var j = 1; j <= prop.numKeys; j++) {
            var it = linear ? KeyframeInterpolationType.LINEAR : KeyframeInterpolationType.BEZIER;
            prop.setInterpolationTypeAtKey(j, it, it);
            if (prop.isSpatial) { prop.setSpatialContinuousAtKey(j, false); prop.setSpatialTangentsAtKey(j, [0, 0, 0], [0, 0, 0]); }
        }
        if (linear) return;
        for (var j = 1; j < keys.length; j++) {
            var k = keys[j];
            var a = [new KeyframeEase(0, k.eout || 16.67)], b = [new KeyframeEase(0, k.ein || 16.67)];
            prop.setTemporalEaseAtKey(j, prop.keyInTemporalEase(j), a);
            prop.setTemporalEaseAtKey(j + 1, b, prop.keyOutTemporalEase(j + 1));
        }
    }

    // ---------- text ----------
    function textLayer(comp, T) {
        var l = comp.layers.addText(T.text);
        var sp = l.property("ADBE Text Properties").property("ADBE Text Document");
        var td = sp.value;
        td.resetCharStyle(); td.resetParagraphStyle();
        td.font = pickFont(T.font); td.fontSize = T.size; td.applyFill = true; td.fillColor = (T.look == "big") ? [0.102, 0.694, 0.941] : hex(T.color); td.applyStroke = false;
        td.tracking = T.tracking;
        td.justification = T.just == "L" ? ParagraphJustification.LEFT_JUSTIFY : (T.just == "R" ? ParagraphJustification.RIGHT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY);
        sp.setValue(td);
        l.name = T.text;
        l.threeDLayer = true;
        var tr = l.property("ADBE Transform Group");
        tr.property("ADBE Anchor Point").setValue([0, 0, 0]);
        tr.property("ADBE Position").setValue([T.x, T.y, T.z]);
        if (T.path) {
            var pk = [];
            for (var q = 0; q < T.path.length; q++) pk.push({ t: T.path[q][0], v: [T.path[q][1], T.path[q][2], T.path[q][3]] });
            setKeys(tr.property("ADBE Position"), pk, true);
        }
        tr.property("ADBE Scale").setValue([T.scale, T.scale, T.scale]);
        l.inPoint = T.t; l.outPoint = T.end;

        // entry, word by word ON the spoken word: expression selector over the aligned start times (from inPoint)
        var big = T.look == "big";
        var dur = big ? 0.42 : 0.34;
        var anims = l.property("ADBE Text Properties").property("ADBE Text Animators");
        anims.addProperty("ADBE Text Animator");
        var a = anims.property(1); a.name = "WORD SYNC IN";
        a.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        a = anims.property(1);
        var ap = a.property("ADBE Text Animator Properties");
        ap.addProperty("ADBE Text Position 3D");
        a = anims.property(1); ap = a.property("ADBE Text Animator Properties"); ap.addProperty("ADBE Text Opacity");
        a = anims.property(1); ap = a.property("ADBE Text Animator Properties"); ap.addProperty("ADBE Text Blur");
        a = anims.property(1); ap = a.property("ADBE Text Animator Properties");
        ap.property("ADBE Text Position 3D").setValue([0, big ? 90 : -70, 0]);
        ap.property("ADBE Text Opacity").setValue(0);
        ap.property("ADBE Text Blur").setValue([30, 30]);
        var sel = a.property("ADBE Text Selectors").property(1);
        try { sel.property("ADBE Text Range Type2").setValue(3); } catch (e) { log("basedOn " + e.toString()); }   // words
        sel.property("ADBE Text Amount").expression =
            "// each word starts on its aligned time (seconds after the layer's in point)\n" +
            "var w = [" + T.words.join(",") + "];\n" +
            "var i = Math.max(0, Math.min(textIndex, w.length) - 1);\n" +
            "var s = inPoint + w[i];\n" +
            "var v = ease(time, s, s + " + dur + ", 100, 0);\n" +
            "[v, v, v];";

        var fx = l.property("ADBE Effect Parade");
        function setp(e, mn, v) { try { e.property(mn).setValue(v); } catch (er) { log("param " + mn + ": " + er.toString()); } }
        if (big) {
            // the user's neon look from Reel 2: Drop Shadow, Gradient Ramp, CC Light Sweep, Drop Shadow 2, Deep Glow 2
            try {
                fx.addProperty("ADBE Drop Shadow"); var e1 = fx.property(fx.numProperties);
                setp(e1, "ADBE Drop Shadow-0001", [0.1, 0.06, 0.03, 1]); setp(e1, "ADBE Drop Shadow-0002", 45 * 2.55);
                setp(e1, "ADBE Drop Shadow-0003", 125); setp(e1, "ADBE Drop Shadow-0004", 8); setp(e1, "ADBE Drop Shadow-0005", 14);
                fx.addProperty("ADBE Ramp"); var e2 = fx.property(fx.numProperties);
                setp(e2, "ADBE Ramp-0002", [0.102, 0.694, 0.941, 1]); setp(e2, "ADBE Ramp-0004", [0.055, 0.306, 0.937, 1]);
                fx.addProperty("CC Light Sweep"); var e3 = fx.property(fx.numProperties);
                setp(e3, "CC Light Sweep-0004", 494); setp(e3, "CC Light Sweep-0006", 110);
                fx.addProperty("ADBE Drop Shadow"); var e4 = fx.property(fx.numProperties);
                setp(e4, "ADBE Drop Shadow-0005", 277);
                if (HAS_DEEPGLOW) {
                    fx.addProperty("PEDG2"); var e5 = fx.property(fx.numProperties);
                    setp(e5, "PEDG2-0017", 666); setp(e5, "PEDG2-0018", 0.109); setp(e5, "PEDG2-0020", 66);
                } else {   // built-in Glow instead of the paid Deep Glow 2
                    log("FALLBACK built-in Glow (Deep Glow 2 not used) on " + T.text);
                    fx.addProperty("ADBE Glo2"); var e5 = fx.property(fx.numProperties);
                    setp(e5, "ADBE Glo2-0002", 60); setp(e5, "ADBE Glo2-0003", 60); setp(e5, "ADBE Glo2-0004", 1.1);
                }
            } catch (e) { log("neon " + T.text + ": " + e.toString()); }
        } else {
            fx.addProperty("ADBE Fill"); fx.property(1).name = "COLOR TEXT";
            fx.property(1).property("ADBE Fill-0002").setValue(hex(T.color).concat([1]));
            fx.addProperty("ADBE Drop Shadow"); var ds = fx.property(fx.numProperties);
            ds.property("ADBE Drop Shadow-0002").setValue(120);
            ds.property("ADBE Drop Shadow-0004").setValue(0);
            ds.property("ADBE Drop Shadow-0005").setValue(30);
        }

        // exit: the user's own preset, placed so it ends on the layer's out point; the preset also carries a Source
        // Text, so the text document is put back right after
        if (T.exit && EXIT_PRESET.exists) {
            comp.time = Math.max(T.t + 0.05, T.end - T.exit_dur);
            l.applyPreset(EXIT_PRESET);
            l.property("ADBE Text Properties").property("ADBE Text Document").setValue(td);
        }
        return l;
    }

    try {
        new File(LOG).remove();
        log("start " + TAG + " | SAFE=" + SAFE + " DeepGlow=" + HAS_DEEPGLOW + " PixDither=" + HAS_PIXDITHER);
        if (!app.project || !app.project.file) throw new Error("no saved project open");
        app.beginSuppressDialogs();
        var F = reelFolders(job.name);
        // rebuilding this reel: drop only its own previous items (inside its folder)
        var old = [];
        var subs = [F.comp, F.plate, F.broll, F.audio, F.matte];
        for (var s = 0; s < subs.length; s++) for (var i = subs[s].numItems; i >= 1; i--) old.push(subs[s].item(i));
        for (var o = 0; o < old.length; o++) old[o].remove();

        var plate = imp(job.plate); plate.parentFolder = F.plate;
        var voice = imp(DIR + "voice.wav"); voice.parentFolder = F.audio;
        var comp = app.project.items.addComp(job.name, job.w, job.h, 1, job.dur, 25);
        comp.parentFolder = F.comp;
        comp.bgColor = [0.04, 0.04, 0.045];
        // audio: the finished mix (voice + music ducked + typing + whoosh) plays; the stems are filed for the mix
        var mixF = new File(DIR + "mix.wav");
        if (mixF.exists) {
            var mix = imp(DIR + "mix.wav"); mix.parentFolder = F.audio;
            comp.layers.add(mix).name = "AUDIO MIX";
            var stems = ["01_voice", "02_typing", "03_whoosh", "04_music"];
            for (var si = 0; si < stems.length; si++) {
                var sf = new File(DIR + "stems/" + stems[si] + ".wav");
                if (sf.exists) { var st = imp(sf.fsName); st.parentFolder = F.audio; }
            }
        } else comp.layers.add(voice).name = "VOICE (guide)";
        var brolls = {};

        for (var i = 0; i < job.scenes.length; i++) {
            var S = job.scenes[i];
            var L;
            if (S.broll) {
                if (!brolls[S.kind]) { brolls[S.kind] = imp(DIR + "broll_" + S.kind + ".mp4"); brolls[S.kind].parentFolder = F.broll; }
                L = comp.layers.add(brolls[S.kind]);
                L.startTime = S.t0;
                L.property("ADBE Transform Group").property("ADBE Position").setValue([540 - (S.broll.x - 0.5) * 3840 * job.ps, 960, 0]);
            } else {
                L = comp.layers.add(plate);
                L.startTime = 0;
                L.property("ADBE Transform Group").property("ADBE Position").setValue([540, 960, 0]);
            }
            L.threeDLayer = true;
            L.property("ADBE Transform Group").property("ADBE Scale").setValue([job.ps * 100, job.ps * 100, job.ps * 100]);
            L.inPoint = S.t0; L.outPoint = S.t1;
            L.name = (S.broll ? "BROLL " + S.kind : "TALK") + " " + i;
            L.audioEnabled = false;
            try {
                L.property("ADBE Effect Parade").addProperty("ADBE Tile"); var mt = L.property("ADBE Effect Parade").property(1);
                mt.property("ADBE Tile-0004").setValue(125); mt.property("ADBE Tile-0005").setValue(125); mt.property("ADBE Tile-0006").setValue(1);
            } catch (e) { log("tile " + e.toString()); }
            if (S.card) {   // vignette + dither adjustment that fades in over the close-up
                try {
                    var adj = comp.layers.addSolid([1, 1, 1], "Adjustment Layer 1", job.w, job.h, 1);
                    adj.adjustmentLayer = true; adj.inPoint = S.t0; adj.outPoint = S.t1;
                    if (HAS_PIXDITHER) { try { var pd = adj.property("ADBE Effect Parade").addProperty("WUNK PixDither"); adj.property("ADBE Effect Parade").property(1).property("WUNK PixDither-0013").setValue(7); } catch (e) { log("pixdither " + e.toString()); } }
                    else log("FALLBACK no PixDither (vignette only)");
                    var vg = adj.property("ADBE Effect Parade").addProperty("CS Vignette");
                    adj.property("ADBE Effect Parade").property(adj.property("ADBE Effect Parade").numProperties).property("CS Vignette-0002").setValue(34.8);
                    var op = adj.property("ADBE Transform Group").property("ADBE Opacity");
                    op.setValueAtTime(S.t0, 0); op.setValueAtTime(Math.min(S.t0 + 1.2, S.t1), 100);
                } catch (e) { log("adj " + e.toString()); }
            }

            var cam = comp.layers.addCamera("Camera " + (i + 1), [540, 960]);
            cam.inPoint = S.t0; cam.outPoint = S.t1;
            var co = cam.property("ADBE Camera Options Group");
            co.property("ADBE Camera Zoom").setValue(job.zoom);
            co.property("ADBE Camera Depth of Field").setValue(1);
            co.property("ADBE Camera Aperture").setValue(S.card ? 400 : 17.7);
            var pk = [], ik = [], fk = [];
            for (var k = 0; k < S.cams.length; k++) {
                var C = S.cams[k], z = -job.zoom / C.f;
                pk.push({ t: C.t, v: [C.x, C.y, z], eout: C.eout, ein: C.ein });
                ik.push({ t: C.t, v: [C.x, C.y, 0], eout: C.eout, ein: C.ein });
                fk.push({ t: C.t, v: -z, eout: C.eout, ein: C.ein });
            }
            var tg = cam.property("ADBE Transform Group");
            setKeys(tg.property("ADBE Position"), pk, S.linear);
            setKeys(tg.property("ADBE Anchor Point"), ik, S.linear);
            if (S.card) {
                var fkc = []; for (var q = 0; q < fk.length; q++) fkc.push({ t: fk[q].t, v: Math.max(100, fk[q].v - 40) });
                setKeys(co.property("ADBE Camera Focus Distance"), fkc, S.linear);
            } else setKeys(co.property("ADBE Camera Focus Distance"), fk, S.linear);

            for (var t = 0; t < S.texts.length; t++) {
                try { textLayer(comp, S.texts[t]); }
                catch (e) { log("text " + S.texts[t].text + ": " + e.toString() + " line " + String(e.line)); }
            }
            log("scene " + i + " ok");
        }
        comp.time = 0;
        organize();
        app.project.save();
        app.endSuppressDialogs(false);
        log("saved " + app.project.file.fsName);
        log("done");
    } catch (e) {
        log("FATAL " + e.toString() + " line " + String(e.line));
    }
})();
