// ADS PRO v3 builder for motion (port of build_ae4.jsx). Reads <ROOT>/<tag>/job.json (design3.py) and builds the
// reel into a NEW motion project: plate segments + b-roll as 3D layers, one camera per scene with baked keys, 3D
// texts whose words enter exactly when spoken (expression selector on the aligned word times), an exit animation on
// texts that leave before their take, and every item filed in folders. No render here: render.sh renders the saved
// project with motion-cli.
// Run (render.sh does it):  motion-cli script <prelude.jsx + build_ec.jsx> --save-as <out>.ecproj
//   prelude: var ADSPRO_TAG='r1'; var ADSPRO_ROOT='/abs/work/'; var ADSPRO_LOG='/abs/work/r1/build.log';
//
// What changed from the After Effects build (references/motion.md):
// - Deep Glow 2 (paid, not in motion) -> two stacked built-in Glows (wide soft bloom + tight core).
// - PixDither (third party) -> built-in Noise at a low amount on the blur-card adjustment layer.
// - "CS Vignette" is "CC Vignette" in motion (parameters set by index).
// - CC Light Sweep parameters are set by index (motion names them ec.generate.cclightsweep-NNNN).
// - The author's exit preset (.ffx) does not exist here: the exit is an animator built in code with the preset's
//   motion (rise + fade + blur over 0.792 s, ending on the layer's out point).
// - Fonts: motion has no app.fonts; the licensed fonts are replaced by the free ones in ../fonts unless the job
//   says they are installed (job.licensed_fonts = true). check_requirements.py decides and design3.py writes it.
(function () {
    var TAG = (typeof ADSPRO_TAG === "undefined") ? "r1" : ADSPRO_TAG;
    var ROOT = (typeof ADSPRO_ROOT !== "undefined") ? ADSPRO_ROOT : "./work/";
    var DIR = ROOT + TAG + "/";
    var LOG = (typeof ADSPRO_LOG !== "undefined") ? ADSPRO_LOG : DIR + "build.log";
    var lines = [];
    function log(s) { lines.push(String(s)); try { writeLn(String(s)); } catch (e) { } }

    function readJson(path) {
        var f = new File(path); f.encoding = "UTF-8";
        if (!f.open("r")) throw new Error("cannot open " + path);
        var s = f.read(); f.close();
        return JSON.parse(s);
    }
    var job = readJson(DIR + "job.json");

    var FREE = {   // licensed font -> free look-alike shipped in ../fonts
        "ArticulatCF-ExtraBold": "Montserrat-ExtraBold",
        "AwesomeSerif-BoldExtraTall": "DMSerifDisplay-Regular",
        "PPEditorialNew-Regular": "PlayfairDisplay-Regular",
        "PPEditorialNew-Italic": "PlayfairDisplay-Italic",
        "PlusJakartaSans-SemiBold": "PlusJakartaSans-SemiBold",
        "HelveticaNeue-Medium": "Inter-Regular",
        "CormorantGaramond-BoldItalic": "PlayfairDisplay-Italic"
    };
    var fontsNoted = {};
    function pickFont(ps) {
        if (job.licensed_fonts) return ps;
        var f = FREE[ps] || ps;
        if (f != ps && !fontsNoted[ps]) { fontsNoted[ps] = 1; log("FONT fallback " + ps + " -> " + f); }
        return f;
    }
    function hex(c) { return [parseInt(c.substr(1, 2), 16) / 255, parseInt(c.substr(3, 2), 16) / 255, parseInt(c.substr(5, 2), 16) / 255]; }
    function imp(path) { return app.project.importFile(new ImportOptions(new File(path))); }
    function setp(e, i, v) { try { e.property(i).setValue(v); } catch (er) { log("param " + e.name + "#" + i + ": " + er.toString()); } }
    // motion names the expression selector's properties "basedOn" / "amount" (After Effects: ADBE Text Range Type2 /
    // ADBE Text Expressible Amount): try After Effects' first, so the same code reads both.
    function selProp(sel, ae, ec) { var p = null; try { p = sel.property(ae); } catch (e) { } return p || sel.property(ec); }
    function addFx(layer, mn) { var p = layer.property("ADBE Effect Parade"); p.addProperty(mn); return p.property(p.numProperties); }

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

    // ---------- keyframes ----------
    function setKeys(prop, keys, linear) {
        for (var j = 0; j < keys.length; j++) prop.setValueAtTime(keys[j].t, keys[j].v);
        for (var j = 1; j <= prop.numKeys; j++) {
            var it = linear ? KeyframeInterpolationType.LINEAR : KeyframeInterpolationType.BEZIER;
            prop.setInterpolationTypeAtKey(j, it, it);
            if (prop.isSpatial) {
                try { prop.setSpatialContinuousAtKey(j, false); prop.setSpatialTangentsAtKey(j, [0, 0, 0], [0, 0, 0]); } catch (e) { }
            }
        }
        if (linear) return;
        for (var j = 1; j < keys.length; j++) {
            var k = keys[j];
            try {
                var dims = prop.keyOutTemporalEase(j).length;
                var a = [], b = [];
                for (var d = 0; d < dims; d++) { a.push(new KeyframeEase(0, k.eout || 16.67)); b.push(new KeyframeEase(0, k.ein || 16.67)); }
                prop.setTemporalEaseAtKey(j, prop.keyInTemporalEase(j), a);
                prop.setTemporalEaseAtKey(j + 1, b, prop.keyOutTemporalEase(j + 1));
            } catch (e) { log("ease " + e.toString()); }
        }
    }

    // ---------- text ----------
    function textLayer(comp, T) {
        var l = comp.layers.addText(T.text);
        var sp = l.property("ADBE Text Properties").property("ADBE Text Document");
        var td = sp.value;
        try { td.resetCharStyle(); td.resetParagraphStyle(); } catch (e) { }
        td.font = pickFont(T.font); td.fontSize = T.size; td.applyFill = true;
        td.fillColor = (T.look == "big") ? [0.102, 0.694, 0.941] : hex(T.color); td.applyStroke = false;
        td.tracking = T.tracking;
        td.justification = T.just == "L" ? ParagraphJustification.LEFT_JUSTIFY : (T.just == "R" ? ParagraphJustification.RIGHT_JUSTIFY : ParagraphJustification.CENTER_JUSTIFY);
        sp.setValue(td);
        l.name = T.text;
        l.threeDLayer = true;
        // No layer motion blur: the camera and the text paths jump on every source cut (keys one frame apart), and
        // motion's shutter blends both framings into a double image on the cut frame. The entry blur is the
        // text animator's own Blur.
        l.motionBlur = false;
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

        var big = T.look == "big";
        var dur = big ? 0.42 : 0.34;
        var anims = l.property("ADBE Text Properties").property("ADBE Text Animators");
        // entry, word by word ON the spoken word: expression selector over the aligned start times (from inPoint)
        var a = anims.addProperty("ADBE Text Animator"); a.name = "WORD SYNC IN";
        var sel = a.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
        var ap = a.property("ADBE Text Animator Properties");
        ap.addProperty("ADBE Text Position 3D").setValue([0, big ? 90 : -70, 0]);
        ap.addProperty("ADBE Text Opacity").setValue(0);
        ap.addProperty("ADBE Text Blur").setValue([30, 30]);
        try { selProp(sel, "ADBE Text Range Type2", "basedOn").setValue(3); } catch (e) { log("basedOn " + e.toString()); }   // words
        selProp(sel, "ADBE Text Amount", "amount").expression =
            "var w = [" + T.words.join(",") + "];\n" +
            "var i = Math.max(0, Math.min(textIndex, w.length) - 1);\n" +
            "var s = inPoint + w[i];\n" +
            "var v = ease(time, s, s + " + dur + ", 100, 0);\n" +
            "[v, v, v];";

        // exit (in place of the author's TXT IN.OUT preset): the whole text rises, blurs and fades in the last exit_dur
        if (T.exit) {
            var x = anims.addProperty("ADBE Text Animator"); x.name = "EXIT";
            var xs = x.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
            var xp = x.property("ADBE Text Animator Properties");
            xp.addProperty("ADBE Text Position 3D").setValue([0, big ? -60 : -40, 0]);
            xp.addProperty("ADBE Text Opacity").setValue(0);
            xp.addProperty("ADBE Text Blur").setValue([20, 20]);
            selProp(xs, "ADBE Text Amount", "amount").expression =
                "var d = " + (T.exit_dur || 0.792) + ";\n" +
                "var v = ease(time, outPoint - d, outPoint, 0, 100);\n" +
                "[v, v, v];";
        }

        if (big) {
            // the neon look from Reel 2: Drop Shadow, Gradient Ramp, Light Sweep, Drop Shadow 2, glow (Deep Glow 2 -> 2 Glows)
            try {
                var e1 = addFx(l, "ADBE Drop Shadow");
                setp(e1, 1, [0.1, 0.06, 0.03, 1]); setp(e1, 2, 45 * 2.55); setp(e1, 3, 125); setp(e1, 4, 8); setp(e1, 5, 14);
                var e2 = addFx(l, "ADBE Ramp");
                setp(e2, 2, [0.102, 0.694, 0.941, 1]); setp(e2, 4, [0.055, 0.306, 0.937, 1]);
                var e3 = addFx(l, "CC Light Sweep");
                setp(e3, 4, 494); setp(e3, 5, 30); setp(e3, 6, 110);
                var e4 = addFx(l, "ADBE Drop Shadow");
                setp(e4, 5, 277);
                var g1 = addFx(l, "ADBE Glo2"); g1.name = "Glow wide (Deep Glow 2 substitute)";
                setp(g1, 2, 70); setp(g1, 3, 60); setp(g1, 4, 0.18);
                var g2 = addFx(l, "ADBE Glo2"); g2.name = "Glow core";
                setp(g2, 2, 80); setp(g2, 3, 10); setp(g2, 4, 0.25);
            } catch (e) { log("neon " + T.text + ": " + e.toString()); }
        } else {
            var f1 = addFx(l, "ADBE Fill"); f1.name = "COLOR TEXT";
            f1.property("ADBE Fill-0002").setValue(hex(T.color).concat([1]));
            var ds = addFx(l, "ADBE Drop Shadow");
            setp(ds, 2, 120); setp(ds, 4, 0); setp(ds, 5, 30);
        }
        return l;
    }

    log("start " + TAG + " | motion build | licensed_fonts=" + (job.licensed_fonts ? 1 : 0));
    var top = folder(job.name + " (files)");   // motion keeps item names unique: the folder must not take the comp's name
    var F = { comp: folder("01 Comp", top), plate: folder("02 Footage - Talk", top), broll: folder("03 Footage - B-roll", top),
              audio: folder("04 Audio", top) };

    var plate = imp(job.plate); plate.parentFolder = F.plate;
    var comp = app.project.items.addComp(job.name, job.w, job.h, 1, job.dur, job.comp_fps || 25);
    comp.parentFolder = F.comp;
    comp.bgColor = [0.04, 0.04, 0.045];
    try { comp.shutterAngle = 180; comp.motionBlurSamplesPerFrame = 16; } catch (e) { }
    var mixF = new File(DIR + "mix.wav");
    if (mixF.exists) {
        var mix = imp(DIR + "mix.wav"); mix.parentFolder = F.audio;
        comp.layers.add(mix).name = "AUDIO MIX";
    } else {
        var voiceF = new File(DIR + "voice.wav");
        if (voiceF.exists) { var voice = imp(DIR + "voice.wav"); voice.parentFolder = F.audio; comp.layers.add(voice).name = "VOICE (guide)"; }
    }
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
        L.motionBlur = false;   // see textLayer: motion blur ghosts the cut frame
        L.property("ADBE Transform Group").property("ADBE Scale").setValue([job.ps * 100, job.ps * 100, job.ps * 100]);
        L.inPoint = S.t0; L.outPoint = S.t1;
        L.name = (S.broll ? "BROLL " + S.kind : "TALK") + " " + i;
        try { L.audioEnabled = false; } catch (e) { }
        try {
            var mt = addFx(L, "ADBE Tile");
            setp(mt, 4, 125); setp(mt, 5, 125); setp(mt, 6, 1);
        } catch (e) { log("tile " + e.toString()); }

        if (S.card) {   // vignette + grain adjustment that fades in over the close-up (PixDither -> Noise)
            try {
                var adj = comp.layers.addSolid([1, 1, 1], "Adjustment Layer " + (i + 1), job.w, job.h, 1);
                adj.adjustmentLayer = true; adj.inPoint = S.t0; adj.outPoint = S.t1;
                var nz = addFx(adj, "ADBE Noise"); setp(nz, 1, 4); setp(nz, 2, 0);
                log("FALLBACK Noise instead of PixDither (scene " + i + ")");
                var vg = addFx(adj, "CC Vignette"); setp(vg, 2, 34.8);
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
            catch (e) { log("text " + S.texts[t].text + ": " + e.toString()); }
        }
        log("scene " + i + " ok (" + S.texts.length + " texts)");
    }
    comp.time = 0;
    try { comp.openInViewer(); } catch (e) { }
    log("layers " + comp.numLayers);
    log("done");
    try { var lf = new File(LOG); lf.encoding = "UTF-8"; lf.open("w"); lf.write(lines.join("\n") + "\n"); lf.close(); } catch (e) { }
})();
