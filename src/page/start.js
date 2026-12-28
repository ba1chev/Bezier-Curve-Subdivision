// the files of the page, written here by src/tools/build_page.py
const CORE_WASM = "{{core_wasm}}";
const MICROPYTHON_WASM = "{{micropython_wasm}}";
const VIEW = {{view}};

function decode(text) {
    return Uint8Array.from(atob(text), (symbol) => symbol.charCodeAt(0));
}

// only starting the C++ and the Python code, everything else is written in them
async function start() {
    const core = await createBezier({ wasmBinary: decode(CORE_WASM) });
    const python = await loadMicroPython({
        url: "data:application/wasm;base64," + MICROPYTHON_WASM,
        heapsize: 32 * 1024 * 1024
    });
    python.registerJsModule("bezier_core", {
        run: (request) => core.ccall("runBezier", "string", ["string"], [request])
    });
    for (const [name, code] of Object.entries(VIEW)) {
        python.FS.writeFile("/" + name, code);
    }
    python.runPython("import sys\nsys.path.append('/')\nimport main");
}

const loading = document.getElementById("loading");
try {
    await start();
    loading.hidden = true;
} catch (error) {
    loading.textContent = "Страницата не може да се стартира: " + error.message;
    throw error;
}
