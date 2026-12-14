# Launch AutoDRIVE Simulator (Track 3 Closed-Gap) in Windowed D3D11 Mode
$exe = "E:\AutoDRIVE_Track3_Windows\AutoDRIVE Simulator.exe"
if (-not (Test-Path $exe)) {
    Write-Error "AutoDRIVE Simulator.exe not found at $exe"
    exit 1
}
Write-Host "Launching AutoDRIVE Simulator (1280x720, D3D11)..."
& $exe -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720
