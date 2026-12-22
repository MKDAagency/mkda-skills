# CapCut (desktop) with computer control

Menus can change with the version: if a name differs, look at the screen and adapt, then write the difference in the user's rules.

## Working in the background

- **First of all, the layout**: Default for a horizontal project, Vertical for a vertical one (layout icon, top right). CapCut keeps the last one used, and every button moves with it.
- CapCut in full screen on its own desktop refuses background clicks: ask the user to keep it in a window.
- To undo in the background use the undo button of the timeline toolbar, one step at a time, looking at the timeline after each; the Edit menu may do nothing.
- After a group of clicks on a panel, look at the timeline: a stray click can shorten a clip.
- Use the background computer tools of the app, so the user keeps their mouse. Take a screenshot after every action and zoom to read values: number fields often do not accept typing, so drag the sliders and read the value.
- Never click a toolbar icon you have not read: look its name up first. AI buttons next to the cut buttons apply effects you did not ask for. If one is hit by mistake, undo at once.
- Coordinates change when the layout changes (a track added or removed, a panel resized, also by the user while you work). Take a new screenshot after every add or delete.
- Selecting several clips: drag a box from empty space on the right of the track towards the left, then check every clip is highlighted. Delete them together with the bin.
- A bigger properties panel: drag the divider between the panels and the timeline downwards, and read a whole tab with one zoom.

## Cuts

Cut right to left, so the points you measured do not move. Clip selected, playhead on the point, then the toolbar cut-left or cut-right button. Verify on the timecode first.

## Audio

Separating the voice from a video clip extracts the audio and isolates the voice in one step. Apply the vocal filter once with "apply to all". Volume, fade in and fade out are in the Basic tab of the audio clip.

## Adjustment layers

Panel Adjustment (top left) > "Custom adjustment" > the + on the card puts a 3-second layer at the playhead **on a new track above**. Put the playhead at 0:00 first and check the timecode. Drag the right edge to the end of the video. Each layer has Basic, HSL, Curves, Colour wheels and Mask tabs; scopes appear under the preview while a layer is selected.
In HSL the first filled circle is a colour picked with the eyedropper: use it to correct skin or one garment on its own layer.

Sliders in the background: drags shorter than about 25 px do not register; drag past the target and back in one path, then fine-tune with the small arrows next to the value (1 click = 1 unit). Set all sliders of a panel in one batch and check them with one zoom.

## Filters

Panel Filters > search a name, press Return (typing alone does not filter) > the + on the card with the playhead at 0:00 > drag the edge to the end and set the intensity slider.

## Captions

Panel Captions > Auto captions > spoken language > Generate. With one caption selected, the right panel (Basic tab) has "apply to all main captions": the capitals button, size and a text preset reach every caption. Capitals: select every caption clip > Text tab > the capitals (TT) button; never retype text in capitals, fix only the words and press the button again. Click the preset card with a caption selected to style all captions; if it only opens a preview, drag the preset to the timeline, right-click that clip > copy attributes, delete it, box-select every caption > right-click > paste attributes. Auto captions can invent words: compare each line with an independent transcript of the same cuts. Writing caption text needs full-screen control: text set in the background looks accepted but is not saved, and select-all and delete fail. For each caption: click the clip, wait a moment, click the text field, select all, type. Then read the whole list in the Captions panel (clicking a clip scrolls the list to it). In the background, Return inside that list splits the caption at the cursor. To split a caption into two (needs full-screen control, the keyboard does not reach the app in the background): **lock every track except the captions** (padlock icons), click the ruler at the cut point, click the caption, press the cut button; then, for each half, select it, click the text field in the right panel (Text tab), select all, type the new text. Work from right to left, and do not undo repeatedly: the history goes back letter by letter and then past your earlier edits. Unlock the tracks and read the caption list again.

## Export

Only after the user's yes: Export, the highest resolution and bitrate the user wants, the frame rate of the footage, their folder.

## Scale keyframes

Select the clip, Video > Basic > Transform > Resize. The diamond on the right adds a keyframe at the playhead, which must be inside the clip (1-2 px after its start). Click the ruler at the clip start, click the diamond, triple-click the value, type it, then click a neutral spot of the panel to confirm (Return and Tab do not work, and Cmd+A with the focus on the timeline selects every clip). Do the same 1-2 px before the clip end. Confirm each keyframe twice: the first write on a new keyframe often shows 9999%. Check by selecting another clip and coming back, then reading the value at the start and the end. Without typing it works in the background: playhead on the clip start, click the diamond, raise the value with its up arrow (1 click = 1%), then move to the clip end and raise it again (the keyframe is added by itself). The same arrows set volume (0.1 dB) and fade (0.1 s). If you type instead, you need full-screen control; stop if another app comes to the front. A triple-click does not always select the text, so a typed value can end up appended to the old one (1 + 105 = 1105): after the triple-click look at the field, press Cmd+A only when the field is in edit mode, type, read the value, then click a neutral spot. After every keyframe edit read the start, the middle and the end of every clip.
