# Gallery acceptance

Prepare a private round with A1 and C1 using native yearly billing checkboxes, one-shot CSS entry animations with animation-fill-mode: none, local thumbnails and unequal document heights (e.g. 2000 and 4000 px). Optionally prepare current/1 with the same files before starting the server. Keep B1 unpublished.

Repeat at 1440 and 390 CSS pixels. Prepare the first round with an empty
snapshot. Verify Mobile stays hidden and iframe innerWidth stays 1440 in
Compare and when opened alone. Repeat with explicit "viewports":
[[1440, 900], [390, 844]] for the mobile toggle checks below. Compare an
opted-in refinement with a desktop-only original and verify Mobile is hidden.

1. Verify 2/12 ready, fixed slot order and thumbnail-only grid and slot IDs visible over opaque thumbnails. Tab to Pin A1 and Pin C1, press Space on each, open Compare. Check visible focus.
2. Select yearly in A1. Enable linked scrolling and scroll halfway. Check C1 reaches halfway too, switching between designs at narrow width. Focus the link control. Publish B1. After polling, check focus, scroll and yearly state survive and count reaches 3/12.
3. Wait until entry animations finish. Replay motion, check both animations restart. Switch to mobile width, then back. Escape to the grid and open one design full size. Compare Current beside a redesign if supplied.
4. Refresh. Check A1 and C1 stay pinned. Copy shortlist, paste and verify both round-qualified IDs. Deny clipboard access and repeat using selected text. Publish D1 while the fallback text is selected. Check selection and copy instructions survive polling. Pin B1, verify fallback clears and check three-way comparison.

5. With only Current pinned, verify Copy is disabled. Pin A1 too and verify Compare opens both previews with Current labeled Current. Verify clipboard and fallback text both contain only R1-A1.

6. Publish a byte-for-byte copy of A1's thumb.png in D2. Both cards should
   name the other as a thumbnail match. Add a visual label with a reason,
   then clear it with `label ROUND D2 "-"`. Confirm the automatic match
   remains. Publish a distinct D2 thumbnail on retry. Both warnings should
   disappear without refreshing or changing pins.
