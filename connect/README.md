# Bring your storefront or inquiries into chat

## Storefront fields

Open the [storefront worksheet file](storefront.html) on GitHub and choose **Download raw file** (the down arrow). On a narrow screen, look under **More file actions (⋯) → Raw file content → Download**. Open the saved HTML file in your browser. Choose your listings and enter only the fields you want help with. Review the preview, copy it into the same chat as the skill, and ask for suggested wording. The worksheet works offline and clears when you reload or close it. You choose which changes to save in WeddingPro.

## Inquiry emails

If your assistant already offers a Gmail or Outlook connection, use its own account connection screen. Choose the vendor mailbox that receives notifications. Then use the inquiry instructions in [the skill](../SKILL.md) and identify a message by subject or date. You can also paste a redacted notification directly into chat.

For an assistant that supports local Model Context Protocol (MCP) servers, the optional Gmail bridge supplies two tools: `list_inquiries` and `read_inquiry`. The assistant writes the proposed reply in chat. You review the text and send it through your chosen channel. Marketplace addresses can be relays. Check the destination before replying. [Example of marketplace email behavior](https://help.honeybook.com/en/articles/10412831-use-gmail-lead-finder-to-capture-leads-and-create-projects-with-honeybook-ai)

### Connect Gmail locally

1. Create a Gmail label named **WeddingPro** and apply it to one notification you want to share. In Gmail, applying a label to a conversation can label several messages. Check the contents of that label.
2. Follow Google’s desktop quickstart to enable the Gmail API, configure consent, register a **Desktop app** OAuth client, and download its client JSON. For an External app in Testing, add your own Google account as a test user. Workspace administrators may need to allow the app. [Google’s Gmail desktop quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python)
3. Download this repository, install [uv](https://docs.astral.sh/uv/getting-started/installation/), and run the following from the repository directory, replacing the example path. This opens Google’s own consent page. Google’s read-only scope covers the mailbox. The bridge limits its responses to the WeddingPro label in code. Selected text will be visible to your AI provider. The offline grant is saved in your operating system’s credential store. Use a desktop session with a working system keyring.

```sh
uv run connect/gmail_bridge.py connect "/full/path/to/your-desktop-client.json"
```

4. In your assistant’s local MCP settings, add the following command and arguments. Replace the script path with its absolute path. In JSON on Windows, forward slashes work. If the host cannot find `uv`, use the absolute path to the executable. Restart the connection after saving.

```json
{
  "mcpServers": {
    "weddingpro-inquiries": {
      "command": "uv",
      "args": ["run", "/full/path/to/connect/gmail_bridge.py", "serve"]
    }
  }
}
```

5. Ask: “List the subjects of my labeled WeddingPro inquiries. Let me choose one, then draft a reply in chat.” An empty list means the connection found no labeled messages. A notification containing only a link can establish that an inquiry arrived. Copy the inquiry text from WeddingPro if the details are missing.

If Google reports that the grant expired, run the connect command again. To disconnect, run `uv run connect/gmail_bridge.py disconnect`, remove the MCP entry from the assistant and revoke the app in your [Google Account connections](https://myaccount.google.com/connections). If the system keyring is unavailable, use your assistant’s existing mailbox connection or share selected text.

## Direct WeddingPro synchronization

This release supports vendor-reviewed copy and email intake. Live storefront reads and writes through a WeddingPro partner integration remain pending. To implement them, obtain official authorization for the intended vendor use, partner authentication and scope documentation, and a test storefront. A successful Gmail sign-in grants access to Gmail. Storefront assignments, edits and public listing checks are separate. [WeddingPro vendor support](https://pros.weddingpro.com/vendor-support/) · [Platform terms](https://www.theknotww.com/terms-of-use)
