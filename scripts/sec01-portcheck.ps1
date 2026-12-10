# SEC-01: bereikt een guest (tailnetlid zonder groepen, bv. media-test) geen interne of
# managementzone? Draai dit op de laptop terwijl Tailscale met het guest-account verbonden is.
# Het script toont alleen OPEN of GESLOTEN per poort. Het bewaart niets en gebruikt geen geheimen.
# Gebruik: .\scripts\sec01-portcheck.ps1

$checks = @(
    @{ Naam = "edge01 Traefik (HTTPS)";        Host = "100.121.49.89";  Poort = 443;   Verwacht = "OPEN" },
    @{ Naam = "edge01 SSH (beheer)";           Host = "100.121.49.89";  Poort = 22;    Verwacht = "GESLOTEN" },
    @{ Naam = "media01 SSH (beheer)";          Host = "100.108.133.79"; Poort = 22;    Verwacht = "GESLOTEN" },
    @{ Naam = "media01 Jellyfin rechtstreeks"; Host = "100.108.133.79"; Poort = 8096;  Verwacht = "GESLOTEN" },
    @{ Naam = "media01 adminapp rechtstreeks"; Host = "100.108.133.79"; Poort = 8080;  Verwacht = "GESLOTEN" },
    @{ Naam = "media01 uitnodigingspagina";    Host = "100.108.133.79"; Poort = 8081;  Verwacht = "GESLOTEN" },
    @{ Naam = "media01 Authentik rechtstreeks"; Host = "100.108.133.79"; Poort = 9000; Verwacht = "GESLOTEN" },
    @{ Naam = "game01 SSH (beheer)";           Host = "100.78.172.19";  Poort = 22;    Verwacht = "GESLOTEN" },
    @{ Naam = "game01 Minecraft";              Host = "100.78.172.19";  Poort = 25565; Verwacht = "GESLOTEN" },
    @{ Naam = "game01 RCON";                   Host = "100.78.172.19";  Poort = 25575; Verwacht = "GESLOTEN" }
)

function Test-Poort($hostnaam, $poort) {
    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $r = $client.BeginConnect($hostnaam, $poort, $null, $null)
        if ($r.AsyncWaitHandle.WaitOne(3000) -and $client.Connected) { return "OPEN" }
        return "GESLOTEN"
    } catch { return "GESLOTEN" } finally { $client.Close() }
}

foreach ($c in $checks) {
    $uitkomst = Test-Poort $c.Host $c.Poort
    $oordeel = if ($uitkomst -eq $c.Verwacht) { "OK" } else { "AFWIJKING" }
    "{0,-34} {1,15}:{2,-6} {3,-9} (verwacht {4}) {5}" -f $c.Naam, $c.Host, $c.Poort, $uitkomst, $c.Verwacht, $oordeel
}
