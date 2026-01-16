# AutoOps Dashboard Testing Script (PowerShell)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   AutoOps Dashboard Testing" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if services are running
Write-Host "1. Checking if services are running..." -ForegroundColor Yellow

try {
    $backendHealth = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -ErrorAction Stop
    Write-Host "   ✅ Backend is running" -ForegroundColor Green
    Write-Host "      Status: $($backendHealth.status)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Backend is NOT running" -ForegroundColor Red
    Write-Host "      Start it with: cd backend; python -m uvicorn main:app --port 8000" -ForegroundColor Yellow
}

try {
    $telemetryHealth = Invoke-RestMethod -Uri "http://localhost:8001/health" -Method Get -ErrorAction Stop
    Write-Host "   ✅ Telemetry service is running" -ForegroundColor Green
    Write-Host "      Status: $($telemetryHealth.status)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Telemetry service is NOT running" -ForegroundColor Red
    Write-Host "      Start it with: cd telemetry_service; python -m uvicorn server:app --port 8001" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "2. Testing dashboard API..." -ForegroundColor Yellow

try {
    $dashboard = Invoke-RestMethod -Uri "http://localhost:8000/api/dashboard" -Method Get -ErrorAction Stop
    Write-Host "   ✅ Dashboard API is working" -ForegroundColor Green
    if ($dashboard.active_incident) {
        Write-Host "      Active Incident: $($dashboard.active_incident.service)" -ForegroundColor Gray
    } else {
        Write-Host "      No active incident (start a scenario to see data)" -ForegroundColor Gray
    }
} catch {
    Write-Host "   ❌ Dashboard API failed" -ForegroundColor Red
    Write-Host "      Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "3. Testing scenario start..." -ForegroundColor Yellow

try {
    $scenario = Invoke-RestMethod -Uri "http://localhost:8001/scenarios/payment_timeout/start" -Method Post -ErrorAction Stop
    Write-Host "   ✅ Scenario started successfully" -ForegroundColor Green
    Write-Host "      Instance ID: $($scenario.instance_id)" -ForegroundColor Gray
    Write-Host "      Total Frames: $($scenario.total_frames)" -ForegroundColor Gray
} catch {
    Write-Host "   ❌ Failed to start scenario" -ForegroundColor Red
    Write-Host "      Error: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "4. Waiting 5 seconds for data to populate..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "5. Checking dashboard data..." -ForegroundColor Yellow

try {
    $dashboard = Invoke-RestMethod -Uri "http://localhost:8000/api/dashboard" -Method Get -ErrorAction Stop
    if ($dashboard.active_incident) {
        Write-Host "   ✅ Dashboard has active incident!" -ForegroundColor Green
        Write-Host "      Service: $($dashboard.active_incident.service)" -ForegroundColor Gray
        Write-Host "      Status: $($dashboard.active_incident.status)" -ForegroundColor Gray
        Write-Host "      Severity: $($dashboard.active_incident.severity)" -ForegroundColor Gray
    } else {
        Write-Host "   ⚠️  No active incident yet (may take a few more seconds)" -ForegroundColor Yellow
    }
    
    if ($dashboard.timeline -and $dashboard.timeline.Count -gt 0) {
        Write-Host "   ✅ Timeline has $($dashboard.timeline.Count) events" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  Timeline is empty (events will appear soon)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "   ❌ Failed to get dashboard data" -ForegroundColor Red
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "   Testing Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "🌐 Open your browser and go to: http://localhost:8000" -ForegroundColor Green
Write-Host ""
Write-Host "You should see:" -ForegroundColor Yellow
Write-Host "  - Dashboard with dark theme" -ForegroundColor Gray
Write-Host "  - Active incident (if scenario started)" -ForegroundColor Gray
Write-Host "  - Timeline filling with events" -ForegroundColor Gray
Write-Host "  - Intelligence panel showing learning data" -ForegroundColor Gray
Write-Host ""

