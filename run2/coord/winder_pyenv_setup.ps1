# Sets up the Python that tools.fe.pyjob uses on Winder: C:\PX2work\winder_py\python (coordinator tool, audit 12-21, P-I).
# Approved by the owner 12-21: Python 3.12 and numpy, scipy, pypardiso into C:\PX2work\winder_py only, downloads from
# python.org and PyPI only, no system change, deleting the folder removes it.
#
# How (the run PC downloads, Winder stays offline):
#   1. On the run PC, into an empty folder <dl>:
#      python.org: python-3.12.10-embed-amd64.zip (the embeddable package: a plain zip, no installer, no registry,
#        no PATH, no launcher). Check its MD5 and size against python.org's release file API
#        (https://www.python.org/api/v2/downloads/release_file/?release=<id>: md5_sum, filesize) and pass the MD5 below.
#      PyPI: `python -m pip download --no-deps --only-binary=:all: --platform win_amd64 --python-version 3.12
#        --implementation cp -d <dl> pip==25.0.1 <every line of winder_py_requirements.txt without its hash>`
#      plus run2/coord/winder_py_requirements.txt and this script.
#   2. Copy <dl> to Winder's C:\PX2work\winder_py\_dl with scp (the runner's SSH config), then on Winder:
#      powershell -NoProfile -ExecutionPolicy Bypass -File C:\PX2work\winder_py\_dl\winder_pyenv_setup.ps1 -Md5 <md5>
# It checks the zip's MD5, unpacks it to C:\PX2work\winder_py\python, checks python.exe's Authenticode signature
# (Python Software Foundation), enables site-packages in python312._pth, installs the wheels offline with
# --require-hashes, and runs a small PARDISO solve. Writes only under C:\PX2work\winder_py; no admin rights.
# Remove everything: Remove-Item -LiteralPath C:\PX2work\winder_py -Recurse -Force
param([Parameter(Mandatory = $true)][string]$Md5, [string]$Version = '3.12.10')
$ErrorActionPreference = 'Stop'
$root = 'C:\PX2work\winder_py'
$dl = Join-Path $root '_dl'
$pyDir = Join-Path $root 'python'
$log = Join-Path $root 'setup.log'
function Write-Log($m) { $l = (Get-Date -Format s) + ' ' + $m; Add-Content -Path $log -Value $l -Encoding UTF8; Write-Output $l }

Write-Log ("setup start: {0}; cores {1}; RAM {2} GB; C: free {3} GB" -f (Get-CimInstance Win32_Processor | Select-Object -First 1).Name,
    (Get-CimInstance Win32_Processor | Measure-Object NumberOfCores -Sum).Sum,
    [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1), [math]::Round((Get-PSDrive C).Free / 1GB, 1))

# 1. the embeddable Python from python.org, checked
$zip = Join-Path $dl "python-$Version-embed-amd64.zip"
$h = (Get-FileHash -Algorithm MD5 -LiteralPath $zip).Hash.ToLower()
if ($h -ne $Md5.ToLower()) { Write-Log "STOP: $zip MD5 $h is not python.org's $Md5"; exit 2 }
if (-not (Test-Path (Join-Path $pyDir 'python.exe'))) { Expand-Archive -LiteralPath $zip -DestinationPath $pyDir }
$py = Join-Path $pyDir 'python.exe'
$sig = Get-AuthenticodeSignature -LiteralPath $py
if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'Python Software Foundation') {
    Write-Log "STOP: python.exe signature $($sig.Status) by $($sig.SignerCertificate.Subject)"; exit 3 }
Write-Log "python.exe signed by: $($sig.SignerCertificate.Subject)"

# 2. site-packages on (the embeddable package ships with `import site` commented out)
$pth = Get-ChildItem -LiteralPath $pyDir -Filter 'python3*._pth' | Select-Object -First 1
$lines = Get-Content -LiteralPath $pth.FullName
if (-not ($lines -contains 'import site')) {
    $lines = @($lines | Where-Object { $_ -ne '#import site' }) + @('Lib\site-packages', 'import site')
    Set-Content -LiteralPath $pth.FullName -Value $lines -Encoding ascii
}

# 3. the wheels, offline, every one checked against its hash
$pip = Get-ChildItem -LiteralPath $dl -Filter 'pip-*.whl' | Select-Object -First 1
$env:PIP_NO_INPUT = '1'; $env:PIP_DISABLE_PIP_VERSION_CHECK = '1'; $env:PIP_NO_CACHE_DIR = '1'
& $py "$($pip.FullName)\pip" install --no-index --find-links $dl --require-hashes -r (Join-Path $dl 'winder_py_requirements.txt') --no-warn-script-location *>> $log
if ($LASTEXITCODE) { Write-Log 'STOP: pip install failed (see setup.log)'; exit 5 }

# 4. check: a small SPD solve with PARDISO, the same call the FE scripts make (a file: PS 5.1 mangles quotes in -c)
$check = @'
import numpy as np, scipy, scipy.sparse as sp, pypardiso
n = 2000
A = sp.diags([-1.0, 2.0001, -1.0], [-1, 0, 1], shape=(n, n), format="csr")
b = np.ones(n)
s = pypardiso.PyPardisoSolver(mtype=2)
U = sp.triu(A, format="csr"); U.sort_indices()
x = s.solve(U, b)
r = float(np.abs(A @ x - b).max())
assert r < 1e-8, r
print(f"PYENV_OK numpy {np.__version__} scipy {scipy.__version__} pypardiso residual {r:.1e}")
'@
$checkPy = Join-Path $root 'pyenv_check.py'
Set-Content -LiteralPath $checkPy -Value $check -Encoding ascii
$out = (& $py $checkPy 2>&1) -join ' '
Write-Log $out
if ($out -notmatch 'PYENV_OK') { Write-Log 'STOP: the PARDISO check failed'; exit 6 }
Write-Log "setup done: $py"
