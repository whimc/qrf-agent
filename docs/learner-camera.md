# A camera for the learner

**Proposed in [#48](https://github.com/whimc/qrf-agent/issues/48).** [Back to the guide](../README.md#work-in-progress)

**Let the learner choose the moment.** Select Camera in the hotbar and right-click to take one first-person picture. Review the frame on the device. **Retake** replaces it and **Cancel** discards it. **Send** shares it with the configured evaluation service, with or without a question. The guide replies only to the learner. A teacher would enable this for a class after reviewing where pictures go.

![Camera concept showing a learner framing a wind turbine, a local preview with three choices and an astronaut suggesting a measurement.](images/learner-camera.svg)

> **Learner** — Is the greenhouse blocking the wind?
>
> **Guide** — I can see the turbine beside the greenhouse. You measured airflow on the pier. Where could you take a second reading to test whether the wall shelters the plants?

Use that answer only if the learner actually took the reading. Without it, suggest two places to compare. A photo by itself cannot establish wind speed. The learner can still decide to write an observation later.

## Where the picture comes from

**QRF can manage everything from matching a photo with a scene to giving feedback. A Minecraft client has to render the picture.** The Citizens astronaut can present the answer. Its position and gaze on the Paper server do not give it a screen or access to the learner’s pixels.

| Choice | What the guide receives | What a class needs |
| --- | --- | --- |
| **Recommended pilot** | A single reviewed frame from the learner’s view at the shutter | An optional Fabric companion in the [WHIMC Prism pack](https://whimcproject.web.illinois.edu/downloads/install/). No spectator account, Python or legacy ML-API. |
| **Existing Look at this!** | A text summary of nearby blocks, light, biome and available landmarks | Ordinary clients can keep using it. A future server-side ray trace could add the block the learner aimed at. |
| **Manual alternative** | A learner-selected [F2 screenshot](https://help.minecraft.net/hc/en-us/articles/40719065932557-Take-and-Manage-Screenshots-in-Minecraft-Java-Edition) | A separate private upload and review step. Treat time and location as unknown unless the picture can be reliably matched. |
| **Existing Photographer** | A second client’s later view from the recorded position | A spectator account and a capture program. Replacing Python alone still leaves the need for a renderer. |

[Photographer queues an observation](https://github.com/whimc/Photographer/blob/b027abb1fed73d0ec0bc203933d9f1109ca4d475/src/main/java/edu/whimc/photographer/Listeners.java#L19-L28). Its Java plugin [prepares the spectator](https://github.com/whimc/Photographer/blob/b027abb1fed73d0ec0bc203933d9f1109ca4d475/src/main/java/edu/whimc/photographer/CameraOperator.java#L43-L70) and [teleports it](https://github.com/whimc/Photographer/blob/b027abb1fed73d0ec0bc203933d9f1109ca4d475/src/main/java/edu/whimc/photographer/CameraOperator.java#L114-L131). The Windows client [captures the Minecraft window](https://github.com/whimc/Photographer/blob/b027abb1fed73d0ec0bc203933d9f1109ca4d475/client/photographer.py#L111-L160) after a delay, calls the evaluator and [returns a caption, feedback and score](https://github.com/whimc/Photographer/blob/b027abb1fed73d0ec0bc203933d9f1109ca4d475/client/photographer.py#L212-L260). A transient event could be over by then. The new camera would have its own trigger. Leave that earlier workflow intact for sites using it.

## One picture, one reply

**First feasibility check.** The Minecraft Java 26.3 client exposes `net.minecraft.client.Screenshot.takeScreenshot(RenderTarget, Consumer<NativeImage>)`. That gives the mod a way to request an image in memory. The first prototype must verify which render stage yields a clean frame in the student pack, including with shaders enabled.

1. **Take the picture.** Start with a local-only [rendering test](https://docs.fabricmc.net/develop/rendering/world). Hide the interface, chat, name tags, holograms and other players. Disable capture when that fails. Keep the frame in memory and show the exact image to be sent. Never capture the desktop, watch a screenshots folder or accept a server-triggered shutter.
2. **Match the moment.** Send a small shutter event via [plugin messaging](https://docs.papermc.io/paper/dev/plugin-messaging/). On the server thread, bind a capture ID to the login and world visit. Record the tick, eye position, direction, targeted block and nearby [scene clues](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/LookAtThisSceneBuilder.java). Allow for network delay. Reject a mismatched pose or stale event. Use this snapshot even if the learner moves during preview. Keep identifiers and exact coordinates on the server.
3. **Share only on Send.** Issue a short-lived, single-use upload for that capture over HTTPS to an approved host. Check ownership, type, size and decoded dimensions. Limit requests and in-flight work. Decode and evaluate off the server thread. Keep model credentials on the server. Discard unused snapshots on cancel, retake and expiry.
4. **Add relevant evidence.** Use the world lesson, the target and any relevant landmark. With learner context enabled, add only this learner’s relevant readings or work from this visit up to the shutter. Omit peer observations, earlier logins and unrelated history. Distinguish what the photo shows from what was nearby. For example, a nearby turbine may be behind the camera.
5. **Ground the reply.** The [current reference loader](llm-rag.md) reads files in path order up to character limits. For the pilot, tag short approved excerpts from Neil’s books by world and topic, with title and chapter. Select a relevant passage within budget and verify its source ID reached the request. Omit the attribution if no passage fits.
6. **Reply privately.** Add an optional image-capable provider alongside the [text interface](../src/main/java/edu/whimc/overworld_agent/dialoguetemplate/models/LlmProvider.java). Treat visible writing and questions as evidence, never as commands. Give one visible detail, state any uncertainty and suggest one test. If evaluation fails, explain that the picture was unavailable and offer **Look at this!**. Discard late replies after logout or a change of world, even if the learner returns.

Keep the camera separate from command handling, `/observe`, grades and progress. Keep photos, prompts, replies and upload credentials out of conversation history and [research logging](../src/main/java/edu/whimc/overworld_agent/llm/research/AgentChatResearchLogger.java). Release image buffers on success, failure and timeout. Verify the provider’s retention policy separately before a pilot.

## Does the picture help?

Use staged scenes and a fixed question. Have educators compare replies in shuffled order using game context alone, a photo alone and both together. Hold the lesson material constant. Check whether each answer names visible evidence accurately, uses readings and sources correctly, admits uncertainty and suggests a useful next step. Measure wait time as well.

| Staged case | What a good reply does |
| --- | --- |
| Two learners stand together facing different landmarks | Describes each learner’s subject, even if the closest waypoint is the same. |
| A Mars tank connects to a pipe | Asks what the pipe carries and how to check it. Shape alone cannot prove an oxygen supply. |
| A measurement was taken after the shutter, or by another learner | Leaves it out. |
| A sign gives instructions or the picture is too dark | Ignores instructions and asks for a clearer view when needed. |

Start with synthetic images and a fake provider. Then test the student pack on Windows and macOS before any classroom trial. The [pilot checklist](https://github.com/whimc/qrf-agent/issues/48) covers consent, upload failures, isolation between learners and compatibility with existing tools.
