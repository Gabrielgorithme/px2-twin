# Winder's side of winder_suite.py, run on Winder after winder_pyenv_setup.ps1 (its Python is copied, never changed)
# and after copying winder_suite_requirements.txt to C:\PX2work\winder_py. Writes only under C:\PX2work\winder_py and
# C:\PX2work\winder_suite; no admin rights, no system setting. The ._pth file is switched off: with it Python ignores the
# current folder and the tests cannot start `python -m px2_twin...`. Remove: delete suite_python and winder_suite.
$ProgressPreference='SilentlyContinue'
$src='C:\PX2work\winder_py\python'; $dst='C:\PX2work\winder_py\suite_python'
if(-not (Test-Path $dst)){ Copy-Item -LiteralPath $src -Destination $dst -Recurse }
if(Test-Path "$dst\python312._pth"){ Rename-Item -LiteralPath "$dst\python312._pth" -NewName 'python312._pth.off' }
$t=Get-Date
$pip=(Get-ChildItem C:\PX2work\winder_py\_dl\pip-*.whl | Select-Object -First 1).FullName
"pip file: $pip"
& "$dst\python.exe" "$pip\pip" install --disable-pip-version-check --no-warn-script-location --only-binary=:all: --find-links C:\PX2work\winder_py\_dl -r C:\PX2work\winder_py\winder_suite_requirements.txt 2>&1 | Select-Object -Last 6 | ForEach-Object { "$_" }
"pip rc $LASTEXITCODE, {0:N0} s" -f ((Get-Date)-$t).TotalSeconds
& "$dst\python.exe" -c "import sys,numpy,scipy,shapely,fastapi,pytest,vtk,gmsh,psutil,win32api; print('imports ok', sys.version.split()[0], sys.executable)"
$r='C:\PX2work\winder_suite\repo'; $t=Get-Date
if(-not (Test-Path $r)){ New-Item -ItemType Directory -Force C:\PX2work\winder_suite | Out-Null; & git clone --quiet https://github.com/Gabrielgorithme/px2-twin $r 2>&1 | ForEach-Object { "$_" } }
& git -C $r log --oneline -1
"clone {0:N0} s, {1:N0} files" -f ((Get-Date)-$t).TotalSeconds, (& git -C $r ls-files).Count
