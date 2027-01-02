<!-- ======================================================== -->
<!-- 16-BIT DEV CARTRIDGE — HERO TITLE SCREEN                 -->
<!-- ======================================================== -->

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
    <img src="./assets/hero-dark.svg" alt="Mahmoud Fathy — Software Engineer | Backend, Systems &amp; AI | Cairo, Egypt" width="900" />
  </picture>
</div>

<p align="center">
  <strong>Software Engineer</strong> focused on backend architecture, clean system boundaries, and shipping end-to-end products in TypeScript, Python, and C++.
</p>

<!-- ======================================================== -->
<!-- PLAYER STATUS / CHARACTER SHEET                          -->
<!-- ======================================================== -->

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/player-card-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/player-card-light.svg" />
    <img src="./assets/player-card-dark.svg" alt="Character Sheet: Mahmoud Fathy Ali — Software Engineer (Backend, Systems &amp; Applied AI), B.Sc. Computer Engineering at Cairo University. Guilds: IEEE EMBS CUSB Web Dev Vice Head, Cairo University Racing Team SWE Member. Awards: 1st TCCD Research Day 2026, 4th IEEE ESPC 2026, Top 30/300+ ECPC 2026." width="900" />
  </picture>
</div>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/divider-light.svg" />
    <img src="./assets/divider-dark.svg" alt="" width="900" />
  </picture>
</div>

<!-- ======================================================== -->
<!-- FLAGSHIP BUILDS — 4 CARTRIDGES                           -->
<!-- ======================================================== -->

### Flagship Cartridges

<table align="center" width="100%">
  <tr>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cart-nuzulna-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/cart-nuzulna-light.svg" />
        <img src="./assets/cart-nuzulna-dark.svg" alt="CART-01: Nuzulna — Modular Backend Platform (190+ APIs)" width="430" />
      </picture>
      <p><b>Apartment Rental Platform</b> <em>(team project)</em> — backend architecture spanning <b>190+ API endpoints across 7 modules</b> with role-based permissions for tenants, landlords, moderators, staff, and admins.</p>
      <ul>
        <li>Built the <b>properties, rentals, and reviews</b> modules inside strict public-interface boundaries enforced by automated architecture tests.</li>
        <li>Configured PR merge gates (typecheck, lint, format, unit &amp; e2e tests, production build) and integrated <b>Neon PostgreSQL</b>, <b>Cloudinary</b>, and <b>Ably</b>.</li>
      </ul>
      <p><code>NestJS</code> <code>TypeScript</code> <code>PostgreSQL</code> <code>Neon</code> <code>Ably</code></p>
      <p>
        <a href="https://nuzulna.vercel.app/"><b>Live App</b></a> ·
        <a href="https://nuzulna-backend.vercel.app/api/v1/health"><b>Live API</b></a> ·
        <a href="https://muhmd95.github.io/nuzulna-backend/"><b>Architecture Explorer</b></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cart-tracera-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/cart-tracera-light.svg" />
        <img src="./assets/cart-tracera-dark.svg" alt="CART-02: Tracera — Research Paper &amp; AI Image Forensics (0.951 AUC)" width="430" />
      </picture>
      <p><b>Research Paper &amp; AI-Generated Image Detector</b> <em>(team project)</em> — GramNet v3 classifier distinguishing real photos from GAN and Diffusion syntheses with <b>88.6% accuracy and 0.951 AUC</b> on unseen images.</p>
      <ul>
        <li>Designed and ran the case studies extracting statistical results from the research methodology.</li>
        <li>Built the hardened <b>Flask</b> API (rate limiting, upload validation, security headers), containerized on <b>Hugging Face Spaces</b>, plus a Chrome extension.</li>
      </ul>
      <p><code>Python</code> <code>PyTorch</code> <code>XGBoost</code> <code>Flask</code> <code>Docker</code></p>
      <p>
        <a href="https://ma7moud05-tracera.hf.space/"><b>Live Demo</b></a> ·
        <a href="https://github.com/Mahmoud-Fathy5/Tracera"><b>GitHub</b></a>
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cart-voxa-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/cart-voxa-light.svg" />
        <img src="./assets/cart-voxa-dark.svg" alt="CART-03: Voxa — Offline Edge AI Android (under 30ms)" width="430" />
      </picture>
      <p><b>Assistive Speech Translator</b> <em>(team project)</em> — offline Android app turning the vocalizations of non-speaking autistic children into natural <b>Egyptian Arabic speech</b>.</p>
      <ul>
        <li>Owned the <b>on-device recognition model</b> matching each child's sounds fully offline in <b>under 30 ms</b>.</li>
        <li>Presented at <b>CU AI Nexus Hackathon 2026</b> (Healthcare &amp; Inclusive AI).</li>
      </ul>
      <p><code>Machine Learning</code> <code>Android</code> <code>Edge Inference</code> <code>TFLite</code></p>
      <p>
        <a href="https://github.com/Jasminex6/Project_Voxa"><b>GitHub</b></a> ·
        <a href="https://voxa-web-pi.vercel.app/en"><b>Web Platform</b></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/cart-risc-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/cart-risc-light.svg" />
        <img src="./assets/cart-risc-dark.svg" alt="CART-04: Pipelined RISC Processor — 6-Stage VHDL on Cyclone V (554 ALMs)" width="430" />
      </picture>
      <p><b>32-Bit 6-Stage Pipelined Von-Neumann RISC CPU</b> in <b>VHDL</b> synthesized for Intel <b>Cyclone V</b> FPGA (<b>554 ALMs / 2%</b>, 29-instruction ISA, unified <code>4096×32</code> M10K RAM).</p>
      <ul>
        <li>Full EX1 forwarding, 3-stage Load-Use hazard detection, micro-op <code>SWAP</code> expansion, <code>INT-as-CALL</code> interrupts, and deterministic reset/halt FSMs.</li>
        <li>Includes a two-pass Python assembler, adversarial VHDL testbenches, and a <b>GHDL + Yosys</b> interactive RTL explorer.</li>
      </ul>
      <p><code>VHDL</code> <code>Cyclone V FPGA</code> <code>Python</code> <code>GHDL</code> <code>Yosys</code></p>
      <p>
        <a href="https://mahmoud-fathy5.github.io/PipelinedProcessor/"><b>Interactive RTL Explorer</b></a> ·
        <a href="https://github.com/Mahmoud-Fathy5/PipelinedProcessor"><b>GitHub</b></a>
      </p>
    </td>
  </tr>
</table>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/divider-light.svg" />
    <img src="./assets/divider-dark.svg" alt="" width="900" />
  </picture>
</div>

<!-- ======================================================== -->
<!-- EQUIPMENT LOADOUT / TECH INVENTORY                       -->
<!-- ======================================================== -->

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/inventory-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/inventory-light.svg" />
    <img src="./assets/inventory-dark.svg" alt="Equipped Loadout (RPG Action Hotbar) — Languages: TypeScript, JavaScript, Python, C++, C, SQL, VHDL. Backend &amp; Data: Node.js, NestJS, Express, REST APIs, PostgreSQL, MongoDB, Prisma, JWT. ML &amp; Systems: PyTorch, XGBoost, Scikit-learn, TFLite, Flask, FPGA / RTL. DevOps &amp; Cloud: Git, GitHub Actions, Docker, Linux, Neon, Cloudinary, Ably." width="900" />
  </picture>
</div>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/divider-light.svg" />
    <img src="./assets/divider-dark.svg" alt="" width="900" />
  </picture>
</div>

<!-- ======================================================== -->
<!-- HIGH SCORES & GUILDS                                     -->
<!-- ======================================================== -->

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/trophies-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/trophies-light.svg" />
    <img src="./assets/trophies-dark.svg" alt="High Scores 2026: 1st Place TCCD Research Day 2026; 4th Place IEEE Egyptian Student Paper Contest (ESPC) 2026; Top 30 of 300+ teams at Egyptian Collegiate Programming Contest (ECPC) 2026. Guilds: Web Development Vice Head at IEEE EMBS CUSB; Software Development Member at Cairo University Racing Team." width="900" />
  </picture>
</div>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/divider-light.svg" />
    <img src="./assets/divider-dark.svg" alt="" width="900" />
  </picture>
</div>

<!-- ======================================================== -->
<!-- CONNECT / INSERT COIN BAR                                -->
<!-- ======================================================== -->

<div align="center">
  <a href="mailto:ma7moud200600@gmail.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/btn-email-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/btn-email-light.svg" />
      <img src="./assets/btn-email-dark.svg" alt="Email Mahmoud Fathy" width="168" />
    </picture>
  </a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://www.linkedin.com/in/mahmoud-fathy-77ba13369/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/btn-linkedin-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/btn-linkedin-light.svg" />
      <img src="./assets/btn-linkedin-dark.svg" alt="LinkedIn — Mahmoud Fathy" width="168" />
    </picture>
  </a>
  &nbsp;&nbsp;&nbsp;
  <a href="https://github.com/Mahmoud-Fathy5">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/btn-github-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/btn-github-light.svg" />
      <img src="./assets/btn-github-dark.svg" alt="GitHub — Mahmoud-Fathy5" width="168" />
    </picture>
  </a>
</div>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/footer-light.svg" />
    <img src="./assets/footer-dark.svg" alt="Press F5 to keep building — Cairo, Egypt" width="900" />
  </picture>
</div>

<!--
  Profile owner: Mahmoud Fathy Ali (@Mahmoud-Fathy5)
  Last reviewed: 2026-12-30
  Review triggers: new flagship project, internship/role change, major competition award, broken live demo URL
-->
