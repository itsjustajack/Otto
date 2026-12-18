# Attribution — what Otto is built on

Otto itself is MIT (see `LICENSE`). The parts below are other people's
work, used under their licences, with thanks. Nothing in this repo is
copied from Grok Bot or any closed app — those were studied for what they
can do, and the code here is our own.

## The app's own code and design

- **Otto** — the merged app (this repo), MIT.
- **Jetchat look** — design reference only, from Google's
  [compose-samples](https://github.com/android/compose-samples)
  (Apache-2.0). The look was rebuilt in our own HTML/CSS; no Google code
  or art was copied.
- **mdui look** — [zdhxiong/mdui](https://github.com/zdhxiong/mdui)
  (MIT), Material 3 Expressive feel.
- **Mocha look** — [Catppuccin](https://github.com/catppuccin/catppuccin)
  Mocha palette (MIT).

## Libraries and patterns inside the app

- **open-bot-avatar** — bot faces, drawn live from the gallery.
  [Dominik Scholz / open-bot-avatar](https://github.com/DominikScholz/open-bot-avatar)
  (MIT).
- **Phosphor icons** — the line icons in the app.
  [phosphor-icons](https://github.com/phosphor-icons/phosphor-home)
  (MIT).
- **graphify** — the memory graph's shape and behaviour.
  [graphify](https://github.com/graphify) (Apache-2.0).
- **nanobot** — the PC-side brain (the gateway Otto talks to).
  [nanobot-ai/nanobot](https://github.com/nanobot-ai/nanobot) (MIT).
- **rakazo** — routine triggers, shared memory, approval modes, Pages
  and the skills-library shape. The code was NOT pasted in (rakazo is a
  TypeScript monorepo; Otto is one HTML file) — the designs were rebuilt
  in Otto's own code.
  [rakazo](https://github.com/rakazo/rakazo) (Apache-2.0).

## Skills in `skills/` (each pack keeps its own licence where it has one)

- **mattpocock/skills** — 39 agent skills, the books in the library.
  [mattpocock/skills](https://github.com/mattpocock/skills) (MIT,
  Matt Pocock). `skills/mattpocock/LICENSE` is included.
- **janestreet/agent_skills** — the Socratic tutor (`/tutor`).
  [janestreet/agent_skills](https://github.com/janestreet/agent_skills)
  (MIT). `skills/janestreet/LICENSE.md` is included.
- **anatomy** — the visual explainer (`/anatomy`).
  [wheresryan22/anatomy](https://github.com/wheresryan22/anatomy) (MIT).
  `skills/anatomy/LICENSE` is included.
- **REA** — 5 reverse-engineering skills.
  [morluto/rea](https://github.com/morluto/rea) (MIT).
- **vovy** — 5 skills (context, memory, prompts).
  [Vovy-AI/vovy-cli](https://github.com/Vovy-AI/vovy-cli) (MIT).
- **Scientific Agent Skills** — 177 science skills.
  [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)
  (MIT).
- **Understand-Anything** — 10 agents + 9 skills for explaining a
  project one piece at a time.
  [Egonex-AI/Understand-Anything](https://github.com/Egonex-AI/Understand-Anything)
  (MIT).
- **markitdown** — the skill for reading documents as Markdown.
  [microsoft/markitdown](https://github.com/microsoft/markitdown) (MIT).

## What is NOT in here

- No Grok Bot code, images, icons, text or branding.
- No closed or paid app's code, art, icons, text or branding.
- No AGPL code.
