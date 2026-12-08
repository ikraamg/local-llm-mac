// Asks before any command that leaves this Mac or loses work; refuses it when no one is watching.
import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";

const outwardOrDestructivePatterns = [
	/\b(ssh|scp|rsync|psql|mysql)\b/,
	/\bprod-gate\b/,
	/\bgit\s+(push|stash|clean)\b/,
	/\bgit\s+reset\s+--hard\b/,
	/\bgh\s+(pr\s+(create|merge|comment|close|ready|edit|review)|issue|release|repo\s+(create|delete))\b/,
	/\bgh\s+api\b.*(-X|--method)\s*(POST|PUT|PATCH|DELETE)/i,
	/\bcurl\b.*(-X|--request)\s*(POST|PUT|PATCH|DELETE)/i,
	/\brm\s+-[a-z]*r/,
	/\bsudo\b/,
];

export default function (pi: ExtensionAPI) {
	pi.on("tool_call", async (event, ctx) => {
		if (event.toolName !== "bash") return undefined;
		const command = event.input.command as string;
		if (!outwardOrDestructivePatterns.some((pattern) => pattern.test(command))) return undefined;
		const reason = "Refused by outward-guard. NOTHING in this command ran, including any part before && or ;. Run the safe parts as their own command, and say what you would run for the rest.";
		if (!ctx.hasUI) return { block: true, reason };
		const choice = await ctx.ui.select(`Run this command?\n\n  ${command}`, ["No", "Yes"]);
		return choice === "Yes" ? undefined : { block: true, reason };
	});
}
