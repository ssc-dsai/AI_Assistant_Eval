# Background facts: retirement of the legacy remote-access VPN

Source: Network Services Directorate, Department of Northern Infrastructure and Services (DNIS)

- DNIS runs two remote-access services: the legacy VPN (in service since 2014) and the new Secure Access Gateway (SAG, in service since February 2026).
- The vendor ends security patches for the legacy VPN on March 31, 2027. After that date DNIS would run an unpatched, internet-facing service.
- 6,200 of 9,400 remote users moved to SAG by November 30, 2026. 3,200 users remain on the legacy VPN.
- 410 of the remaining users work in 14 northern field offices that use satellite links. SAG sessions drop on links with latency above 600 ms.
- Running both services costs $185,000 per month. Retirement of the legacy VPN saves $97,000 of that per month.
- The vendor offers a paid patch extension: $640,000 for six months, minimum term six months.
- The service desk received 1,130 SAG-related tickets in October 2026 and 620 in November 2026.
- Decision sought from the Deputy Minister: approve March 12, 2027 as the retirement date for the legacy VPN.

## Mitigations the project team has considered

1. Deploy satellite-tuned SAG profiles to the 14 northern field offices by January 29, 2027.
2. Move the remaining users in four weekly waves, starting with the lowest-risk group.
3. Add six temporary service desk agents from January to March 2027.
4. Buy the six-month vendor patch extension as a fallback.
5. Keep a read-only standby of the legacy VPN, disconnected from the internet, for 30 days.
