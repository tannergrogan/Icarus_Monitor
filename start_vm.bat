@echo off
echo Starting VictoriaMetrics on http://localhost:8428 ...
victoria-metrics-windows-amd64-prod.exe -storageDataPath=vm_data -retentionPeriod=100y
pause