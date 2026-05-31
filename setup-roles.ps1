# Adds 'User' and 'Administrator' App Roles to the existing Flask-Entra-Notes-Test registration.
# Run once from Windows PowerShell / PowerShell 7.
# Requires: Install-Module Microsoft.Graph -Scope CurrentUser

$AppId = "1cc4b858-20ae-43da-ae84-506eeb8851c5"

Write-Host "Connecting to Microsoft Graph..." -ForegroundColor Cyan
Connect-MgGraph -Scopes "Application.ReadWrite.All" -TenantId "097f33a9-6fc9-423f-923e-f9e3a3122986"

$app = Get-MgApplication -Filter "AppId eq '$AppId'"
if (-not $app) {
    Write-Error "App with AppId $AppId not found. Check the tenant and your permissions."
    exit 1
}

Write-Host "Found app: $($app.DisplayName) ($($app.Id))" -ForegroundColor Green

# If roles already exist with these values, skip to avoid duplicates
$existing = $app.AppRoles | Where-Object { $_.Value -in @("User", "Administrator") }
if ($existing.Count -gt 0) {
    Write-Host "App Roles already exist:" -ForegroundColor Yellow
    $existing | ForEach-Object { Write-Host "  - $($_.Value) ($($_.Id))" }
    Write-Host "No changes made." -ForegroundColor Yellow
    exit 0
}

$userRoleId  = [System.Guid]::NewGuid().ToString()
$adminRoleId = [System.Guid]::NewGuid().ToString()

$newRoles = @(
    @{
        Id                 = $userRoleId
        DisplayName        = "User"
        Description        = "Regular user — sees the User panel"
        Value              = "User"
        AllowedMemberTypes = @("User")
        IsEnabled          = $true
    },
    @{
        Id                 = $adminRoleId
        DisplayName        = "Administrator"
        Description        = "Administrator — sees the Administrator panel"
        Value              = "Administrator"
        AllowedMemberTypes = @("User")
        IsEnabled          = $true
    }
)

# Merge with any roles that already exist on the app (preserving them)
$allRoles = @($app.AppRoles) + $newRoles

Update-MgApplication -ApplicationId $app.Id -AppRoles $allRoles

Write-Host ""
Write-Host "App Roles created successfully!" -ForegroundColor Green
Write-Host "  User role ID:          $userRoleId"
Write-Host "  Administrator role ID: $adminRoleId"
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. In the Azure portal, go to: Enterprise Applications > Flask-Entra-Notes-Test > Users and groups"
Write-Host "  2. Click 'Add user/group', pick a user, and assign them the 'User' or 'Administrator' role."
Write-Host "  3. Repeat for each account you want to test with."
Write-Host "  4. Run the Flask app:  python app.py"
