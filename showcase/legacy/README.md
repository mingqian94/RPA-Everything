# Legacy imports

This directory preserves historical project source that has been consolidated
into RPA-Everything for reference and future migration work. Its contents are
not discovered as runnable Skills, are not covered by the framework's current
support claims, and must not be scheduled as-is.

## WeChat Moments publisher

[`wechat-moment/`](wechat-moment/) is the imported snapshot of the former
standalone repository at commit `e008ee938382198e45be28c2d745e1284d478d68`.
It includes desktop and mobile implementation experiments plus their original
handoff notes.

The supported migration target is the framework's existing mobile surface:

- Android: use `core.android` and a per-device, supervised workflow. Validate
  each device and app version before any real action.
- iPhone: use `core.ios` only for preparation, clipboard transfer, app launch,
  and evidence capture. Final in-app actions remain manual.
- Desktop publishing: retain as historical reference only. Do not represent it
  as a supported workflow or run it unattended.

Publishing is an external side effect. Any future runnable successor must
default to a draft or preparation step, require an explicit confirmation for a
real publish, and include a verified post-action result check.
