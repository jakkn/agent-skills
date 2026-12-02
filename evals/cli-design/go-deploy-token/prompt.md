---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I'm writing a Go CLI called `shipit` that deploys a built artifact to our internal deploy API (POST https://deploy.internal/api/v1/releases). It needs an API token, the target environment (staging or prod), and the artifact path. Deploying to prod should be harder to do by accident. Write main.go using cobra.
