# UI Rules (Dave-Standard, Python and C#)

**Above all: simple and uncluttered.** If something can be removed, remove it. Show only what matters
right now. These rules came from real iterations; follow them to skip the same corrections.

## 1. Less
- Don't add a control, option, panel or tab until it's needed. Remove options nobody uses; make the
  choice you always make the default (e.g. one line thickness for the whole set, not "as drawn").
- **Hide what doesn't apply. Never grey it out.** No box shape: no padding or corner controls. Circle: no corner radius.
  Per-item settings show only when an item is selected.
- **Start in the plain default view** ("All items"). Never reopen a filtered or hidden state on launch.
- **Say where you are.** Outside the default view, show its name and a way back ("Show all icons").
  The default view needs no title. The active item in a list is clearly marked.
- Keep the selection UI to what's used. No tag clouds, chip rows or extra filters unless asked for.

## 2. No notes in the UI
- No explanatory text under or beside controls. Put it in a small **(i)** hover tip.
- Placeholders are a few words. Empty states are one short line. Feedback goes in the toolbar note.
- Labels are one or two words. If it needs a sentence, it needs a tip or a redesign.

## 3. Settings that read at a glance
- **One row pattern only: `label | control`, label on the left**, muted, in a fixed-width column. Never mix
  "label above" and "label beside" in one app. A label always belongs to the control on its row.
- Group rows under bold headings (Colors / Box / Effects), general to specific. Related controls stay together.
- A slider shows its value at the right of the track, with units ("30%", "off").
- A setting for the selected item sits beside the global setting it modifies (e.g. "This icon: Allow depth" under Depth).

## 4. Gaps and alignment
- Scale: **10** between panels and around the window · **14** inset inside a panel (one inset per panel) ·
  **6** between inline controls · **3** between rows · **16** above a section heading.
- Adjacent elements share edges. A search field, the grid under it and its first tile start at the **same x**.
  Controls stacked in a column share one visible left edge.
- Align what the eye sees, not the widget box: a slider's track and a dropdown's border, not their frames.
- Verify by measuring (`winfo_rootx()`, or pixels in a screenshot), not by eye.

## 5. Scrolling
- Every vertical area that overflows scrolls with the **mouse wheel** under the pointer (inner area first when nested).
  An area that fits does nothing. The scrollbar shows only when content overflows.

## 6. Honest previews and safe data
- A preview shows exactly what will be produced, nothing extra (no page color behind a circle).
- Deleting takes two clicks and is recoverable (moved to a trash folder, never silently lost).
- Tests build their own sample data and never touch the user's live data. Dev scripts that write data refuse to
  overwrite non-empty data without `--force`.

## Before a screen ships
1. Anything on it that could be removed? 2. Any sentence of text that could be a hover tip? 3. Every row `label | control`?
4. Left edges and gaps on the scale? 5. Does the wheel scroll every overflow? 6. Is hidden what doesn't apply?
