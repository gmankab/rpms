"""Compile the Ghidra modules from their release sources without Gradle downloads."""

import subprocess
from pathlib import Path
from zipfile import ZipFile

modules = []
classpath = ["/usr/share/java/junit.jar", "/usr/share/java/hamcrest/hamcrest.jar"]
for jar in sorted(Path("Ghidra").glob("*/*/lib/*.jar")):
    if jar.stem != jar.parent.parent.name:
        classpath.append(str(jar))
        continue
    modules.append(jar)
    source = jar.with_name(jar.stem + "-src.zip")
    if source.exists():
        with ZipFile(source) as archive:
            archive.extractall("java-src", (p for p in archive.namelist() if p.endswith(".java")))
        source.unlink()

sources = sorted(Path("java-src").rglob("*.java"))
Path("sources.list").write_text("".join(f"{p}\n" for p in sources))
subprocess.run([
    "javac", "-J-Xmx3g", "-encoding", "UTF-8", "-proc:none", "-g",
    "--add-exports", "java.desktop/sun.awt=ALL-UNNAMED",
    "-classpath", ":".join(classpath), "-d", "classes", "@sources.list",
], check=True)

# Use upstream's module boundaries and resources. Only javac output can supply
# a class, and any change in the class inventory must be reviewed on upgrade.
classes = Path("classes")
remaining = {str(p.relative_to(classes)) for p in classes.rglob("*.class")}
for jar in modules:
    rebuilt = jar.with_suffix(".tmp")
    with ZipFile(jar) as source, ZipFile(rebuilt, "w") as target:
        for entry in source.infolist():
            if entry.filename.endswith(".class"):
                data = (classes / entry.filename).read_bytes()
                remaining.discard(entry.filename)
            else:
                data = source.read(entry)
            target.writestr(entry, data)
    rebuilt.replace(jar)
if remaining:
    raise SystemExit(f"Unassigned classes: {sorted(remaining)}")
