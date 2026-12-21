# Sets up the Python that tools.fe.pyjob uses on Winder: C:\PX2work\winder_py\venv (coordinator tool, audit 12-21, P-I).
# Run ON WINDER as the normal user (no admin), copied there and started from msi over the runner's SSH config:
#   scp -F <ssh_config> run2/coord/winder_pyenv_setup.ps1 winder:C:/PX2work/winder_py/
#   ssh -F <ssh_config> winder powershell -NoProfile -ExecutionPolicy Bypass -File C:\PX2work\winder_py\winder_pyenv_setup.ps1
# Winder is also the owner's desktop. This script writes only under C:\PX2work\winder_py (venv, pip cache, logs); it
# changes no PATH, registry, service, firewall or system setting and asks for no admin rights. It stops if anything
# would need more.
# Python: an existing Python 3.12 found by `py -3.12` is used to make the venv (nothing is installed system-wide).
# With none, the script stops, unless -AllowPythonDownload is given: then the official python.org NuGet package
# (a plain zip, no installer) is unpacked into C:\PX2work\winder_py\python. That and the pip packages are downloads:
# run with the coordinator's OK only.
# Packages: the same versions as msi's px2-twin venv for what the in-house FE scripts import. Licences (all free of
# charge): numpy, scipy, psutil, shapely BSD-3; pypardiso BSD-3; mkl, intel-openmp, intel-cmplr-lib-ur Intel Simplified
# Software License (no-cost, redistributable); tbb Apache-2.0; pyamg, trimesh MIT; gmsh GPL-2+; triangle LGPL-3 wrapper
# around Shewchuk's Triangle (free for non-commercial use, which PX2 is).
param([switch]$AllowPythonDownload)
$ErrorActionPreference = 'Stop'
$root = 'C:\PX2work\winder_py'
$venv = Join-Path $root 'venv'
$log = Join-Path $root 'setup.log'
New-Item -ItemType Directory -Force -Path $root | Out-Null
function Write-Log($m) { $l = (Get-Date -Format s) + ' ' + $m; Add-Content -Path $log -Value $l -Encoding UTF8; Write-Output $l }
$env:PIP_CACHE_DIR = Join-Path $root 'pip_cache'
$env:PIP_NO_INPUT = '1'
$env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
$pins = @('numpy==2.5.5', 'scipy==1.18.1', 'pypardiso==0.4.7', 'mkl==2026.2.2', 'intel-openmp==2026.2.1', 'tbb==2023.2.0',
          'psutil==7.2.2', 'shapely==2.2.0', 'triangle==20250106', 'gmsh==4.15.2', 'trimesh==5.2.2', 'pyamg==5.4.1')

Write-Log "setup start on $env:COMPUTERNAME; $((Get-CimInstance Win32_Processor | Select-Object -First 1).Name); cores $((Get-CimInstance Win32_Processor | Measure-Object NumberOfCores -Sum).Sum); RAM $([math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)) GB; C: free $([math]::Round((Get-PSDrive C).Free / 1GB, 1)) GB"
if ((Get-PSDrive C).Free -lt 5GB) { Write-Log 'STOP: less than 5 GB free on C:'; exit 2 }

# 1. a base Python 3.12
$base = $null
try { $base = (& py -3.12 -c 'import sys; print(sys.executable)' 2>$null | Select-Object -First 1) } catch { $base = $null }
if (-not $base) {
    $nuget = Join-Path $root 'python\tools\python.exe'
    if (Test-Path $nuget) { $base = $nuget }
    elseif ($AllowPythonDownload) {
        $zip = Join-Path $root 'python-3.12.10.nupkg.zip'
        Write-Log 'downloading the python.org NuGet package python 3.12.10 (zip, about 15 MB)'
        Invoke-WebRequest -UseBasicParsing -Uri 'https://www.nuget.org/api/v2/package/python/3.12.10' -OutFile $zip
        Expand-Archive -Path $zip -DestinationPath (Join-Path $root 'python') -Force
        $base = $nuget
    } else { Write-Log 'STOP: no Python 3.12 on Winder (py -3.12). Re-run with -AllowPythonDownload after the coordinator says yes.'; exit 3 }
}
Write-Log "base Python: $base"

# 2. the venv and the pinned packages
if (-not (Test-Path (Join-Path $venv 'Scripts\python.exe'))) { & $base -m venv $venv; if ($LASTEXITCODE) { Write-Log 'STOP: venv failed'; exit 4 } }
$py = Join-Path $venv 'Scripts\python.exe'
& $py -m pip install --no-warn-script-location @pins *>> $log
if ($LASTEXITCODE) { Write-Log 'STOP: pip install failed (see setup.log)'; exit 5 }
& $py -m pip freeze | Out-File -Encoding ascii (Join-Path $root 'requirements.lock')

# 3. check: a small SPD solve with PARDISO, the same call the FE scripts make
$check = @'
import numpy as np, scipy, scipy.sparse as sp, pypardiso, psutil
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
# a file, not -c: Windows PowerShell 5.1 mangles double quotes inside native arguments
$checkPy = Join-Path $root 'pyenv_check.py'
Set-Content -Path $checkPy -Value $check -Encoding ascii
$out = & $py $checkPy 2>&1
Write-Log ($out -join ' ')
if (-not (($out -join ' ') -match 'PYENV_OK')) { Write-Log 'STOP: the PARDISO check failed'; exit 6 }
Write-Log "setup done: $py"
