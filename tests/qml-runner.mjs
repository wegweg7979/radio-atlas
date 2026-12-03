// qmltestrunner lives under lib64 on Fedora/Omarchy derivatives and lib on Arch.
import fs from "node:fs"

export function qmlTestRunner() {
  for (const candidate of [process.env.QMLTESTRUNNER, "/usr/lib64/qt6/bin/qmltestrunner",
    "/usr/lib/qt6/bin/qmltestrunner", "/usr/bin/qmltestrunner"])
    if (candidate && fs.existsSync(candidate)) return candidate
  return "qmltestrunner"
}
