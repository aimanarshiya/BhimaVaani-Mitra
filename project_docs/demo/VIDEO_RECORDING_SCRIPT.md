# BhimaVaani Mitra — 90–120 Second Demo Recording Script

## Before recording

- Start the existing Docker Compose application and confirm `http://localhost/` and `/api/v1/health` load successfully.
- Use a clean browser tab and the Telugu workflow. This script uses typed input for reliable, repeatable capture; demonstrate speech only if microphone permission and recognition have been checked on the recording device.
- Use only the synthetic details below. Do not enter a phone number, policy number, or any real farmer information.
- Keep the recording on the actual application. Do not show credentials, browser profile details, terminal environment output, or database tools.

## Synthetic Telugu input

Initial story:

> నా వరి పంట 15/10/2026న వరదల వల్ల దెబ్బతింది.

Use the following answers only when the application asks:

- Farmer name: `డెమో రైతు`
- Location: `కృష్ణా జిల్లా, గుడివాడ మండలం`
- Affected area: `2 ఎకరాల్లో 80 శాతం నష్టం`
- Insurance/evidence prompts: answer `లేదు` or use the visible skip option; evidence is optional.

If a field is extracted differently, correct it in the report preview before confirmation.

## Timed screen-by-screen sequence

| Time | Screen/action | Narration |
|---|---|---|
| 0:00–0:08 | Title card over the live welcome page. | “BhimaVaani Mitra helps farmers prepare a crop-loss report using Telugu or Hindi.” |
| 0:08–0:16 | Show `http://localhost/`; select Telugu and start a demo report. | “I’ll use Telugu and synthetic demo details.” |
| 0:16–0:29 | Type the initial story above and submit it. Show the extracted crop, flood incident, and date. | “The assistant extracts details already present in the farmer’s story.” |
| 0:29–0:47 | Answer the follow-up prompts for the demo name, location, and affected area. Show that missing details are requested rather than silently invented. | “It asks for required information that was not provided.” |
| 0:47–0:57 | If a value is wrong, use the inline edit control and save the corrected synthetic value. | “The farmer can correct information before confirming.” |
| 0:57–1:12 | Open the structured report preview; briefly show the required fields and optional evidence area. | “Here is the structured report. Optional information and evidence remain optional.” |
| 1:12–1:23 | Show completeness/ClaimReady status, then explicitly select the confirmation action. | “The report is confirmed only after the farmer reviews and confirms it.” |
| 1:23–1:38 | Show the generated application reference and open/download the PDF. Briefly show the Telugu report. | “The application creates a reference and a PDF copy of the report.” |
| 1:38–1:48 | End on the report or welcome screen. | “This prepares a structured report. It does not submit a government insurance claim or guarantee eligibility or compensation.” |

Target runtime: about **108 seconds**. Keep the actual prompts and report visible long enough to read; trim only pauses or loading waits, not application content.

## Recording notes

- Use the operating system’s built-in screen recorder or an approved screen-recording app. Save the actual capture as `project_docs/demo/BhimaVaani_Mitra_Demo.mp4`.
- Do not create a mock screen or fabricate a PDF. If any step differs from the script, record what the live application actually displays and describe it accurately.
- The browser speech APIs and Hindi/Telugu voice quality have not been physically verified. Do not imply that speech recognition or spoken audio was tested if using typed input.
