# Kickoff Blueprint Quality Checklist

Use this checklist when generating `<output_dir>/index.html` and `<output_dir>/prototypes/*.html`.

## 1. Content Standards (No Placeholders)
- Never leave any `{{...}}` template token unreplaced.
- Never use Lorem Ipsum or generic filler text; every card, table row, and diagram must reflect the user's actual project.
- Match the language of the user's conversation (English by default, or localize visible labels when the user writes in another language).

## 2. Tech Stack Table Markup (`{{TECH_STACK_ROWS}}`)
Each row in the Tech Stack table should include interactive stance buttons wired to the Feedback Drawer:

```html
<tr>
  <td class="py-3 pr-4 font-medium text-slate-900">Frontend Framework</td>
  <td class="py-3 pr-4 font-semibold text-blue-700">Next.js (App Router)</td>
  <td class="py-3 pr-4 text-slate-600">Vite + React / Remix</td>
  <td class="py-3 pr-4 text-slate-700">Built-in routing, SSR, and API routes speed up full-stack delivery; avoid over-coupling UI state to Server Actions.</td>
  <td class="py-3 whitespace-nowrap space-x-1">
    <button class="stance-btn" data-tech-item="Frontend: Next.js" data-stance="approve">👍 Approve</button>
    <button class="stance-btn" data-tech-item="Frontend: Next.js" data-stance="adjust">🔄 Adjust</button>
    <button class="stance-btn" data-tech-item="Frontend: Next.js" data-stance="question">❓ Discuss</button>
  </td>
</tr>
```

## 3. Interactive UI Prototypes (`prototypes/*.html`)
- Create at least 1 core screen (ideally 2–3 screens covering the primary flow, a detail/modal view, or an empty/loading state).
- Register every screen in `BLUEPRINT_CONFIG.prototypes` inside `index.html`:
  ```js
  { id: "home", label: "Main Workspace", src: "prototypes/home.html" },
  { id: "detail", label: "Detail & Editor", src: "prototypes/detail.html" }
  ```
- Make prototypes genuinely interactive with lightweight inline JS:
  - Clicking tabs, filter pills, toggles, or action buttons should visibly update the UI state.
  - Populate realistic domain-specific mock data.
  - Use responsive CSS (Flexbox/Grid + media queries) so switching between **Desktop**, **Tablet (768px)**, and **Mobile (390px)** in the blueprint viewer genuinely demonstrates the responsive layout.

## 4. Mermaid Diagram Safety
- Always quote Mermaid node labels containing special characters such as parentheses, brackets, colons, or slashes, e.g.:
  `api["API Gateway (FastAPI)"] --> db[("PostgreSQL 16")]`
- Keep diagrams readable (5–12 nodes per diagram) rather than cramming every internal helper into one chart.

## 5. Design Tokens (`{{DESIGN_TOKENS_HTML}}`)
Include concrete visual swatches using inline `style="background: #..."` boxes for primary, neutral, accent, and semantic colors, plus typography scale and border-radius guidelines.
