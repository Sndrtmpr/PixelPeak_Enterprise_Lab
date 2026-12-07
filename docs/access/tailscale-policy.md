{
	"groups": {
		"group:it-admins": ["sandertampere@gmail.com"],
		"group:minecraft": ["sander.testnetwerk@hotmail.com"],
	},

	"tagOwners": {
		"tag:edge":  ["autogroup:admin"],
		"tag:media": ["autogroup:admin"],
		"tag:game":  ["autogroup:admin"],
	},

	"grants": [
		// Alle tailnetgebruikers: alleen DNS en Traefik op edge01
		{
			"src": ["autogroup:member"],
			"dst": ["tag:edge"],
			"ip":  ["tcp:53", "udp:53", "tcp:80", "tcp:443"],
		},

		// Alleen de Minecraft-groep: TCP/25565 op game01
		{"src": ["group:minecraft"], "dst": ["tag:game"], "ip": ["tcp:25565"]},

		// Beheerders: SSH op de drie nodes
		{
			"src": ["group:it-admins"],
			"dst": ["tag:edge", "tag:media", "tag:game"],
			"ip":  ["tcp:22"],
		},
	],

	"tests": [
		// Beheerder (geen Minecraft-groep): VPN-03 voorlopig met dit account
		{
			"src":    "sandertampere@gmail.com",
			"accept": ["tag:edge:443", "tag:game:22", "tag:media:22"],
			"deny":   ["tag:game:25565", "tag:media:8096"],
		},
		// Playtester: VPN-02
		{
			"src":    "sander.testnetwerk@hotmail.com",
			"accept": ["tag:edge:443", "tag:game:25565"],
			"deny":   ["tag:game:22", "tag:media:22", "tag:media:8096"],
		},
	],
}
