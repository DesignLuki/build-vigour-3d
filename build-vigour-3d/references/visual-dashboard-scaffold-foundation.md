# Optional configurable dashboard assembly

Use this reference only when the host requires an editable layout or reusable configuration. Verify compatibility with the existing host before selecting an external package.

## First decision: does the task need an assembly scaffold?

Prefer a scaffold when two or more are true:

- Business users need to adjust chart/card positions after delivery.
- The dashboard has multiple pages, bottom navigation, drill-down, or URL/shareable parameters.
- Components need drag, resize, copy/delete, z-index, or visual configuration.
- Themes, backgrounds, header/footer, card decorations, fonts, or icons must be reusable.
- The team needs exportable JSON config, rollback/reset, or production read-only mode.
- ECharts/Three.js/maps/business panels must communicate through events or configured actions.
- Layout should be based on design-pixel coordinates and then scale to screens.

Prefer hand-written layout when:

- It is a one-off demo with no editing or reuse requirement.
- A simple responsive business dashboard is enough.
- The target stack cannot use React and the scaffold cost outweighs the benefits.

## Architecture model

Think in three layers:

```text
OuterContainer
  HeaderSection   # global title and draggable panels
  MiddleSection   # per-page chart/business/3D blocks
  FooterSection   # global navigation dock
```

Core configuration shape:

```text
DashboardConfig
  outer
  header
  footer
  activePageId
  pages[]
    middle
    chartBlocks[]
    params
```

Design principles:

- Keep `header` and `footer` global for consistent 大屏 chrome.
- Keep page `middle`, `chartBlocks`, and `params` isolated per page.
- Register business/chart/3D blocks independently; the scaffold should not own business logic.
- Serialize layout and visual configuration; keep real data fetching and business behavior in host components.

## Recommended implementation flow

1. **Define delivery mode**
   - Editable internal designer, production read-only dashboard, or both.
   - Default: editable during assembly, `editable={false}` for production.

2. **Map the design to scaffold regions**
   - Global: background, title/header, bottom navigation, common ornaments.
   - Page-level: center/middle area, page params, page-specific blocks.
   - Blocks: indicators, charts, maps, 3D scene, alarm lists, control panels.

3. **Choose pixel-coordinate layout**
   - Default design size: `1920 x 1080` unless user specifies otherwise.
   - Use pixel coordinates for design-fidelity blocks:

   ```ts
   interface ChartBlockLayout {
     i: string;
     x: number;
     y: number;
     w: number;
     h: number;
     zIndex?: number;
     minW?: number;
     minH?: number;
   }
   ```

   - Let preview mode scale the whole screen with `autofit.js` or equivalent.
   - Keep editor panels/toolbars usable; do not blindly scale the entire editor UI.

4. **Register business blocks**
   - Use registration IDs as stable contracts between config and components.
   - Put ECharts, AntV, Three.js, maps, tables, and KPI panels behind registered block components.
   - Ensure every block fills its container: `width: 100%; height: 100%`.

   ```tsx
   import {
     App,
     registerBlock,
     type BlockComponentProps,
   } from '@lius1314/visual-dashboard-scaffold';
   import '@lius1314/visual-dashboard-scaffold/style.css';

   function DevicePanel({ title, pageParams, emit }: BlockComponentProps) {
     return (
       <div style={{ width: '100%', height: '100%' }}>
         <button onClick={() => emit?.('device:select', { id: pageParams?.deviceId })}>
           {title}
         </button>
       </div>
     );
   }

   registerBlock('device-panel', DevicePanel);

   export default function Dashboard() {
     return <App editable defaultEditMode={false} />;
   }
   ```

5. **Design page routing and parameters**
   - Default route pattern: `/#/page/:pageId`.
   - Parameter priority: `URL search params > switchPage params > PageConfig.params`.
   - Use page params for region, device, theme, time range, or drill-down context.

6. **Wire actions and events**
   - Use configured actions for low-code interactions:

   ```ts
   type BlockAction =
     | { type: 'switchPage'; pageId: string; params?: Record<string, unknown> }
     | { type: 'emitEvent'; eventName: string; payload?: unknown }
     | { type: 'custom'; handlerKey: string }
     | { type: 'none' };
   ```

   - Use page-scoped events to prevent old pages from responding after navigation.
   - Prefer explicit event names like `map:regionClicked`, `alarm:open`, `device:select`.

7. **Manage themes and assets**
   - Separate asset categories: backgrounds, card frames, title plates, header/footer ornaments, fonts, icons, business assets.
   - If using package assets, ensure static resources from the package `public/` are copied or served by the host app.
   - Put business-specific assets in independent folders and connect them with `configureImageAssets` or an equivalent asset registry.
   - Never mix user business assets into resettable SDK folders unless backup/reset behavior is clear.

8. **Handle config import/export and persistence**
   - Use exported JSON as the production handoff artifact.
   - Treat `initialConfig` as first-run default, not as a forced overwrite.
   - Provide an explicit reset/restore path for default config.
   - Expect local persistence to protect user edits; do not surprise-overwrite edited dashboards.

9. **Validate delivery**
   - Preview and production mode show no editor handles/toolbars.
   - Header/footer remain global across pages.
   - Page switches preserve intended params.
   - Blocks resize without internal chart clipping; charts call resize when container changes.
   - Events are scoped and cleaned on navigation.
   - Static assets load without 404s.
   - Exported config can recreate the dashboard in a fresh session.

## Quick install pattern

Use only after verifying the package fits the project stack.

```bash
npm install @lius1314/visual-dashboard-scaffold
npm install react react-dom react-router-dom
```

Minimal host entry:

```tsx
import { App } from '@lius1314/visual-dashboard-scaffold';
import '@lius1314/visual-dashboard-scaffold/style.css';

export default function Dashboard() {
  return <App editable defaultEditMode={false} />;
}
```

Production read-only pattern:

```tsx
import { App } from '@lius1314/visual-dashboard-scaffold';
import config from './dashboard-config.json';

export default function Dashboard() {
  return <App editable={false} initialConfig={config} />;
}
```

## Common pitfalls

- Do not treat the scaffold as a chart library; chart/3D/map components still need their own implementation.
- Do not hard-code layout CSS when the requirement is post-delivery visual adjustment.
- Do not assume `initialConfig` overwrites local edits every refresh.
- Do not forget static asset synchronization; missing themes/fonts/images cause production 404s.
- Do not scale editor UI so much that control panels become unusable.
- Do not use global event listeners for page-specific interactions without cleanup.
- Do not overuse the scaffold for a simple fixed page; keep the solution lighter when configuration is unnecessary.
