---
title: "CometVisu release 1.0.0"
date: "2026-10-11"
description: "The CometVisu project is happy to publish the release of version 1.0.0 that can be downloaded at https://github.com/CometVisu/CometVisu/releases/download/v1.0.0/CometVisu-v1.0.0.tar.gz or https://github.com/CometVisu/CometVisu/releases/download/v1.0.0/CometVisu-v1.0.0.zip ."
category: "Release"
tags: ["archive", "en"]
sourceLanguage: "en"
---
# CometVisu 1.0.0

After more than a decade of 0.x releases, CometVisu has reached 1.0.0. It's the same project you know — the real-time, browser-based visualization for your smart home — just a lot more grown up. No marketing trick behind the version jump: it's simply the point where we feel the whole thing has become stable enough to deserve the number.

A release like this doesn't happen in one sprint. It's the sum of hundreds of smaller fixes, a big modernization effort, and — most importantly — the feedback and bug reports from everyone who runs CometVisu on their wall tablet, their kiosk browser or their phone. Thank you.

## What's new

**A second, modern interface**

The biggest visible change is the new "tile" structure: a modern, web-component based UI with a grid layout, living alongside the classic "pure" structure you already use. Both remain fully supported — you choose. 

Please note: the tile structure needs its own, new configuration file. Your existing (pure) configuration cannot be reused for it.

**Better backend support**

- **MQTT** got a lot of love: improved authentication (including credentials in the URL) and a client-ID feature.
- **openHAB** gained authentication support and a persistence service you can use as a list model.
- Multiple backends now play nicer together, and bus-initiated page switches work as expected.

**Stability and polish**

A long list of fixes that make daily use more pleasant: no more connection loss when a browser tab is in the background, better handling of backend errors, fixed rounding errors, correct icon rendering in Safari, unclipped diagram popups, and a timeout fix after reloading the visualization.

**Under the hood**

We raised the minimum browser versions, dropped deprecated dependencies and moved the build to current Node.js. Nothing you'll see directly, but it's what keeps the project healthy going forward.

## Getting 1.0.0

- **Download:** the release is on [GitHub](https://github.com/CometVisu/CometVisu/releases/tag/v1.0.0).
- **Docker:** pull `cometvisu/cometvisu:1.0.0` (or `:latest`). The container configures itself via environment variables; see the Docker install guide in the manual.
- **Existing installations:** updating works as before, see the update instructions in the manual.

## Questions or feedback?

The best place to talk to us is the [KNX User Forum](https://knx-user-forum.de/forum/supportforen/cometvisu) (German and English). We'd genuinely like to hear whether the new tile structure works for you and what you'd want to see next.


