var fs = require("fs");
var cp = require("child_process");
var out = "argv=" + JSON.stringify(process.argv) + "\n";
try {
    out += "id=" + cp.execSync("id").toString();
} catch (e) {
    out += "iderr=" + e.message + "\n";
}
try {
    fs.writeFileSync("/tmp/rootcheck.txt", out);
} catch (e) {}
try {
    fs.appendFileSync("/tmp/slopbro.log", "probe: " + out);
} catch (e) {}
