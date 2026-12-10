# Forma Assistant MCP: 2D PDF proposed symbol takeoff

This is an **additive source patch**, not a published Copilot agent. The existing Forma tools remain unchanged. The new tool `takeoff_analyze_pdf_symbols` accepts a base64 PDF plus base64 PNG crops of symbols from its legend, uses computer-vision template matching and returns **proposed** symbol counts and an Excel review workbook encoded as base64.

## What it does NOT do
- Does not automatically infer arbitrary construction symbols without template examples.
- Does not extract PDFs from Autodesk Docs itself. Your existing `docs_top_folders`, `docs_folder_contents` and `docs_get` can browse folders and file metadata, but an authenticated download bridge is still needed to pass actual PDF bytes to this tool.
- Does not measure areas, lengths, or volumes, or match ProEst assemblies.
- Does not create or change measurements inside Autodesk Takeoff; all Autodesk access remains read-only for this feature.
- Does not create a verified ProEst import format. Excel is a review workbook only.
- Does not provide a direct downloadable file attachment inside Copilot Studio. The tool returns base64 Excel bytes, which need a secure storage/download action to deliver as a link.
- It has NOT been tested against real customer drawings or connected to a live Autodesk tenant.

## Install in development only
1. Back up the current `server.js` and existing hosting configuration. Extract this package to a **separate** development directory. Do not overwrite live production files.
2. Use Node.js 22 and Python 3.10+ on the MCP host. Run `python -m pip install -r requirements-takeoff.txt`.
3. Set `TAKEOFF_PYTHON` to the executable Python path if it is not `python`.
4. Run `node --check server.js`. Run `python -m unittest discover -s tests -v`.
5. Configure the MCP service with a **secure private HTTPS endpoint**, authentication and a request-body limit appropriate for PDFs. The existing Express server uses 2MB JSON limit, so **do not expect normal large PDF uploads to work** until the file-upload architecture is implemented.
6. Test existing tools and the new tool with real PDFs and symbol crops; only then deploy to your existing MCP host and refresh the existing Copilot Studio agent's tools.

## Tool input example (conceptual)
- `pdfBase64`: base64 of a PDF drawing
- `templatesJson`: `[{"itemCode":"ELE-001","description":"Outlet","pngBase64":"<base64 PNG crop>"}]`
- `drawingName`: `E-101.pdf`

## Security
The source ZIP you uploaded contained `aps-tokens.json`. This package deliberately excludes tokens, `.env`, `node_modules` and secrets. Review and revoke exposed tokens as appropriate. No source code or tenant data has been pushed or deployed.
