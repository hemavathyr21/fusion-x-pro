from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fusion X Pro</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #020b24, #063b88, #007caa);
    color: #effaff;
    min-height: 100vh;
    padding: 24px 14px;
}
header {
    max-width: 960px;
    margin: auto;
    text-align: center;
    padding-bottom: 24px;
}
h1 {
    font-size: 40px;
    margin: 8px 0;
    letter-spacing: 3px;
}
header p { color: #b6e9ff; }
main {
    max-width: 960px;
    margin: auto;
    display: grid;
    grid-template-columns: 1.2fr 1fr;
    gap: 20px;
}
.panel {
    background: rgba(3, 20, 55, .65);
    border: 1px solid #3b91d1;
    border-radius: 24px;
    padding: 20px;
    box-shadow: 0 12px 35px #001b4080;
}
h2 { margin-top: 0; }
#display {
    background: #020d25;
    color: #67e8f9;
    border: 1px solid #1769aa;
    border-radius: 14px;
    padding: 16px;
    font-size: 32px;
    text-align: right;
    overflow-x: auto;
    min-height: 70px;
}
#expression {
    min-height: 24px;
    text-align: right;
    color: #9bc9ed;
    overflow-wrap: anywhere;
}
.keys {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 9px;
    margin-top: 14px;
}
button {
    border: 1px solid #2875b7;
    border-radius: 12px;
    background: #123c70;
    color: white;
    padding: 13px 8px;
    font-size: 17px;
    cursor: pointer;
    font-weight: bold;
    transition: transform .15s, background .15s;
}
button:hover { background: #1d5c9c; }
button:active { transform: scale(.95); }
.op { background: #075bc8; }
.equal {
    background: #22d3ee;
    color: #002039;
}
.small { font-size: 14px; padding: 9px 12px; }
input, select {
    width: 100%;
    padding: 12px;
    margin: 6px 0 12px;
    border: 1px solid #3b91d1;
    border-radius: 10px;
    background: #071d42;
    color: white;
    font-size: 16px;
}
#result {
    background: #020d25;
    color: #67e8f9;
    border-radius: 12px;
    padding: 14px;
    overflow-wrap: anywhere;
}
#history {
    list-style: none;
    padding: 0;
    max-height: 210px;
    overflow-y: auto;
}
#history li { margin-bottom: 7px; }
#history button {
    width: 100%;
    text-align: left;
    font-size: 14px;
    overflow-wrap: anywhere;
}
.actions {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 12px;
}
.light {
    background: linear-gradient(135deg, #e0f2fe, #93c5fd, #a5f3fc);
    color: #082a56;
}
.light .panel { background: #ffffffaa; }
@media(max-width: 680px) {
    main { grid-template-columns: 1fr; }
}
</style>
</head>
<body>
<header>
    <h1>FUSION X PRO</h1>
    <p>Smart Scientific Calculator & Unit Converter</p>
    <button class="small" id="theme">Light / Dark</button>
</header>
<main>
<section class="panel">
    <h2>Calculator</h2>
    <div id="expression"></div>
    <div id="display" aria-live="polite">0</div>
    <div class="keys" id="keys"></div>
    <div class="actions">
        <button class="small" id="copy">Copy Result</button>
    </div>
    <p id="status" aria-live="polite"></p>
</section>
<section class="panel">
    <h2>Unit Converter</h2>
    <label for="category">Category</label>
    <select id="category">
        <option value="length">Length</option>
        <option value="weight">Weight</option>
        <option value="temp">Temperature</option>
        <option value="speed">Speed</option>
    </select>
    <label for="amount">Value</label>
    <input type="number" id="amount" placeholder="Enter value">
    <label for="from">From</label>
    <select id="from"></select>
    <label for="to">To</label>
    <select id="to"></select>
    <button class="equal" id="convert">Convert</button>
    <button class="small" id="swap">Swap</button>
    <p id="result" aria-live="polite">Result will appear here</p>
    <h2>History</h2>
    <p>Click a calculation to reuse its answer.</p>
    <ul id="history"></ul>
    <button class="small" id="clear">Clear History</button>
</section>
</main>
<script>
const el = id => document.getElementById(id);
let current = "0";
let previous = null;
let operator = null;
let fresh = true;

function show() {
    el("display").textContent = current;
    el("expression").textContent = operator
        ? previous + " " + operator : "";
}

function record(label, value) {
    const li = document.createElement("li");
    const b = document.createElement("button");
    b.textContent = label;
    b.onclick = () => {
        reset();
        current = String(value);
        show();
    };
    li.appendChild(b);
    el("history").prepend(li);
}

function reset() {
    current = "0";
    previous = null;
    operator = null;
    fresh = true;
    show();
}

function calculate(a, b, op) {
    if (op === "+") return a + b;
    if (op === "-") return a - b;
    if (op === "*") return a * b;
    if (op === "/") return b === 0 ? NaN : a / b;
    return NaN;
}

function setResult(n) {
    current = Number.isFinite(n)
        ? String(Number(n.toPrecision(12))) : "Error";
}

function finish() {
    if (previous === null || !operator || fresh) return;
    const label = previous + " " + operator + " " + current;
    const result = calculate(previous, Number(current), operator);
    setResult(result);
    if (current !== "Error") record(label + " = " + current, current);
    previous = null;
    operator = null;
    fresh = true;
    show();
}

function key(k) {
    el("status").textContent = "";
    if (k === "AC") return reset();
    if (current === "Error") reset();
    if (k === "=") return finish();

    if (k === "DEL") {
        if (!fresh) current = current.slice(0, -1) || "0";
        if (current === "-") current = "0";
    } else if (["+", "-", "*", "/"].includes(k)) {
        if (previous !== null && !fresh) finish();
        if (current === "Error") return;
        previous = Number(current);
        operator = k;
        fresh = true;
    } else if (["sqrt", "x²", "sin", "cos", "%"].includes(k)) {
        const n = Number(current);
        const r = k === "sqrt" ? Math.sqrt(n) :
                  k === "x²" ? n * n :
                  k === "%" ? n / 100 :
                  k === "sin" ? Math.sin(n * Math.PI / 180) :
                  Math.cos(n * Math.PI / 180);
        setResult(r);
        if (current !== "Error")
            record(k + "(" + n + ") = " + current, current);
        fresh = false;
    } else {
        if (fresh) {
            current = "0";
            fresh = false;
        }
        if (k === "." && current.includes(".")) return;
        current = current === "0" && k !== "."
            ? k : current + k;
    }
    show();
}

const buttons = [
    "AC", "DEL", "sqrt", "/",
    "7", "8", "9", "*",
    "4", "5", "6", "-",
    "1", "2", "3", "+",
    "0", ".", "%", "=",
    "x²", "sin", "cos"
];
buttons.forEach(k => {
    const b = document.createElement("button");
    b.textContent = k;
    if (k === "=") b.className = "equal";
    else if (["+", "-", "*", "/", "AC"].includes(k))
        b.className = "op";
    b.onclick = () => key(k);
    el("keys").appendChild(b);
});

document.addEventListener("keydown", e => {
    if (["INPUT", "SELECT", "BUTTON"].includes(e.target.tagName)
        || e.ctrlKey || e.metaKey || e.altKey) return;
    let k = e.key;
    if (k === "Enter") k = "=";
    else if (k === "Backspace") k = "DEL";
    else if (k === "Escape") k = "AC";
    if (buttons.includes(k)) {
        e.preventDefault();
        key(k);
    }
});

el("theme").onclick = () => document.body.classList.toggle("light");
el("clear").onclick = () => el("history").innerHTML = "";
el("copy").onclick = async () => {
    try {
        await navigator.clipboard.writeText(current);
        el("status").textContent = "Result copied!";
    } catch {
        el("status").textContent = "Copy unavailable in this browser.";
    }
};

const units = {
    length: {meter: 1, kilometer: 1000, centimeter: .01, mile: 1609.344},
    weight: {kilogram: 1, gram: .001, pound: .45359237},
    temp: {Celsius: 1, Fahrenheit: 1, Kelvin: 1},
    speed: {"km/h": 1, "m/s": 3.6, mph: 1.609344}
};

function updateUnits() {
    const names = Object.keys(units[el("category").value]);
    for (const id of ["from", "to"]) {
        el(id).innerHTML = "";
        names.forEach(n => el(id).add(new Option(n, n)));
    }
    el("to").selectedIndex = 1;
    el("result").textContent = "Result will appear here";
}

function convert() {
    const category = el("category").value;
    const raw = el("amount").value;
    const a = el("from").value;
    const b = el("to").value;
    if (raw === "") {
        el("result").textContent = "Enter a value first";
        return;
    }
    const n = Number(raw);
    let r;
    if (category === "temp") {
        const c = a === "Fahrenheit" ? (n - 32) * 5 / 9 :
                  a === "Kelvin" ? n - 273.15 : n;
        r = b === "Fahrenheit" ? c * 9 / 5 + 32 :
            b === "Kelvin" ? c + 273.15 : c;
    } else {
        r = n * units[category][a] / units[category][b];
    }
    el("result").textContent = Number.isFinite(r)
        ? n + " " + a + " = " + Number(r.toPrecision(10)) + " " + b
        : "Invalid result";
}

el("category").onchange = updateUnits;
el("convert").onclick = convert;
el("swap").onclick = () => {
    const a = el("from").value;
    el("from").value = el("to").value;
    el("to").value = a;
    convert();
};
updateUnits();
show();
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

if __name__ == "__main__":
    app.run(debug=True)