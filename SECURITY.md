# Security

LinkProbe never executes page content. External checks are opt-in (`--external`); by default nothing leaves the machine. Report vulnerabilities privately to the maintainer.
External checks use a redirect guard: redirects to loopback, private or link-local addresses are blocked, so a public link cannot bounce the checker into an internal network.
