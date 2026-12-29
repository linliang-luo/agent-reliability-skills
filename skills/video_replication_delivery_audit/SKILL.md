---
name: video-replication-delivery-audit
description: "Audit a replicated or re-edited video, draft or project package against the original frame by frame before delivery, and use it for 复刻视频, 剪映草稿 and any edit that must match a reference video."
---

# Video Replication Delivery Audit

## Build the parameter table from the original first

- Probe the original before editing and write down its resolution, frame rate, duration in frames, and every cut, entrance, exit and transition with start and end frame numbers.

- Record each layer in the order it appears, including what it covers, what it replaces over time, and when it stops covering it. A background that is gradually replaced is a sequence, never a single step.

- Record every effect with the exact segment it belongs to, its start and end frames, its layer, and how strong it is at its peak. An effect that lives on a short opening segment must not be spread across the whole clip or image.

- Ask the user about a timing or layer order you cannot settle from the frames instead of guessing it. Mark the open point in the table so the delivery report can name it.

## Diff the build against the table before delivery

- Compare the generated parameters against the table item by item and fix every mismatch before rendering or packaging. Treat a build script error as a stop, never package past it.

- Check short transitions and effects frame by frame at the original frame rate, a few frames either side of the change. Sample the rest of the video at a steady rate, and never treat a static contact sheet as proof of a dynamic effect.

- Check for flicker by extracting consecutive frames across each segment that carries an effect or a grid or collage layout, and compare brightness and content frame to frame against the same frames of the original. Measure per frame brightness or frame difference when flashing is suspected but hard to see, since a repeating spike pattern points at the effect or layer causing it. Flashing that the original does not have is a defect even when single frames look right.

- Confirm no effect from the original was deleted or weakened while fixing another one. Removing a slide, zoom or flash that the original has is a new defect, not a repair.

## Prove a fix changed the output

- Re-render or re-export the same segment after every fix and diff its frames against both the previous version and the original. Deliver only when the frames show the change you intended.

- Stop and inspect the build logs, the package contents and the effect scope fields when a fix produces identical frames. Report what the inspection shows instead of shipping another guess under a new version name, since a renamed copy of the previous output is not a fix.

## Verify the delivered package itself

- Unpack the exact archive or draft folder you are about to send and confirm every referenced file exists, is not empty, and resolves from the path the project records. Check the serialized fields that scope each effect to its segment, since a correct table can still serialize wrong.

- Give the archive a plain ASCII file name when the target editor or system may mishandle other names, and confirm the unpacked project opens or imports where you can test it. Say plainly when import visibility could not be tested on the target app.

## Review and report

- Send key frames and the transition timestamps to the available second reviewers the user has approved, and compare their findings against the original before delivery. Name any reviewer that was unavailable instead of implying the review happened.

- Report what matched, what still differs and which segments you checked frame by frame. Claim the result matches the original only when the frame diff supports it.


