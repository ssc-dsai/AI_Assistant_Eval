# RFC 0147 (raw submission): Let's supercharge our event backbone!

Submitted by: Platform Integration team, DNIS

Our amazing integration platform is the beating heart of the department, and it is time to take it to the next level. Today, 23 applications talk to each other through nightly file drops on an SFTP server. It is slow and clunky. The average record is 14 hours old by the time a downstream application sees it, and last quarter we had 9 failed transfers, 3 of which nobody noticed for more than a day.

We propose a cutting-edge, best-in-class event streaming backbone. Applications publish events to topics; consumers subscribe. It is incredibly powerful. We would run a three-broker cluster in the Canada Central region with a replication factor of 3 and a minimum of 2 in-sync replicas. Retention would be 7 days by default and 30 days for audit topics. Messages use Avro with a schema registry, and the registry enforces backward compatibility. This is a seamless, world-class developer experience.

Throughput is blazing fast. Our proof of concept sustained 4,200 events per second with a p99 publish latency of 38 ms. Expected production peak is 900 events per second, so we have robust headroom.

Security is rock solid. All clients authenticate with mutual TLS. Each topic has an access control list owned by the publishing team. Events must not carry Protected B data in the first release; that needs a separate assessment.

We looked at two alternatives. Option 1: keep SFTP and run transfers every hour. It is cheap, but it does not fix undetected failures. Option 2: a managed cloud queue. It is easy to operate, but it has no replay and the per-message price gets painful above 300 events per second.

Rollout is effortless. Phase 1 (January to March 2027) moves 4 pilot applications. Phase 2 (April to September 2027) moves the remaining 19. SFTP stays up, read-only, until December 31, 2027.

Open questions: who is on call for the brokers outside business hours? Do we need a second region for disaster recovery? What happens to the two vendor applications that cannot emit events?

This game-changing platform will revolutionize how we work!
