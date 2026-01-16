import React, { useMemo, useState } from "react";
import { Box, Text, render } from "ink";
import TextInput from "ink-text-input";

type ApiResponse = {
  target: { kind: string; label: string };
  plan: string[];
  validation: { ok: boolean; issues: string[] };
  answer: string;
};

type HistoryItem = { q: string; a: string };
type TargetKind = "repo" | "user";

const BANNER = [
  "██████╗ ██╗████████╗██╗  ██╗██╗   ██╗██████╗",
  "██╔══██╗██║╚══██╔══╝██║  ██║██║   ██║██╔══██╗",
  "██║  ██║██║   ██║   ███████║██║   ██║██████╔╝",
  "██║  ██║██║   ██║   ██╔══██║██║   ██║██╔══██╗",
  "██████╔╝██║   ██║   ██║  ██║╚██████╔╝██║  ██║",
  "╚═════╝ ╚═╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝",
];

function App() {
  const [input, setInput] = useState("");
  const [status, setStatus] = useState("ready");
  const [plan, setPlan] = useState<string[]>([]);
  const [answer, setAnswer] = useState("");
  const [issues, setIssues] = useState<string[]>([]);
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [target, setTarget] = useState<{ kind: TargetKind; label: string } | null>(
    null
  );
  const [notice, setNotice] = useState("");

  const apiBase = useMemo(
    () => process.env.GITHUB_AGENT_API || "http://127.0.0.1:8910",
    []
  );
  const isInteractive =
    Boolean(process.stdin.isTTY) && process.env.INK_RAW_MODE !== "0";

  const submit = async (value: string) => {
    if (!value.trim()) return;
    if (value.startsWith("/repo ")) {
      const label = value.replace("/repo ", "").trim();
      if (label.includes("/")) {
        setTarget({ kind: "repo", label });
        setNotice(`已设置目标仓库: ${label}`);
      } else {
        setNotice("格式错误，用法: /repo <owner>/<repo>");
      }
      setInput("");
      return;
    }
    if (value.startsWith("/user ")) {
      const label = value.replace("/user ", "").trim().replace(/^@/, "");
      if (label) {
        setTarget({ kind: "user", label });
        setNotice(`已设置目标用户: ${label}`);
      } else {
        setNotice("格式错误，用法: /user <username>");
      }
      setInput("");
      return;
    }
    if (value.startsWith("/clear")) {
      setTarget(null);
      setNotice("已清空目标。");
      setInput("");
      return;
    }

    setStatus("thinking");
    setAnswer("");
    setIssues([]);
    setNotice("");
    const inlineRepoMatch = value.match(/\b([A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+)\b/);
    const inlineUserMatch = value.match(/@([A-Za-z0-9-]{1,39})/);
    const derivedTarget =
      (inlineRepoMatch && { kind: "repo" as const, label: inlineRepoMatch[1] }) ||
      (inlineUserMatch && { kind: "user" as const, label: inlineUserMatch[1] }) ||
      target;
    if (!derivedTarget) {
      setStatus("error");
      setNotice("请先用 /repo 或 /user 设置目标，再提交问题。");
      setInput("");
      return;
    }

    try {
      const payload = {
        query: value,
        history: history.map((item) => [item.q, item.a]),
        target: derivedTarget.label,
      };
      const res = await fetch(`${apiBase}/query`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const errText = await res.text();
        throw new Error(`API ${res.status}: ${errText}`);
      }
      const data = (await res.json()) as ApiResponse;
      setPlan(data.plan || []);
      setIssues(data.validation?.issues || []);
      setAnswer(data.answer || "");
      setHistory((prev) => [...prev, { q: value, a: data.answer || "" }].slice(-6));
      setStatus("done");
    } catch (err) {
      setStatus("error");
      setAnswer(String(err));
    } finally {
      setInput("");
    }
  };

  return (
    <Box flexDirection="column">
      <Box flexDirection="column" marginBottom={1}>
        {BANNER.map((line) => (
          <Text key={line} color="cyan">
            {line}
          </Text>
        ))}
        <Text bold>GitHub 自主调研代理（Ink UI）</Text>
        <Text dimColor>API: {apiBase}</Text>
      </Box>

      {plan.length > 0 && (
        <Box flexDirection="column" marginBottom={1}>
          <Text color="green">研究计划</Text>
          {plan.map((step, idx) => (
            <Text key={`${idx}-${step}`}>
              {idx + 1}. {step}
            </Text>
          ))}
        </Box>
      )}

      {issues.length > 0 && (
        <Box flexDirection="column" marginBottom={1}>
          <Text color="yellow">数据不完整</Text>
          {issues.map((item) => (
            <Text key={item}>- {item}</Text>
          ))}
        </Box>
      )}

      {notice && (
        <Box flexDirection="column" marginBottom={1}>
          <Text color="cyan">{notice}</Text>
        </Box>
      )}

      {target && (
        <Box flexDirection="column" marginBottom={1}>
          <Text dimColor>
            当前目标: {target.kind === "repo" ? "仓库" : "用户"} {target.label}
          </Text>
        </Box>
      )}

      {answer && (
        <Box flexDirection="column" marginBottom={1}>
          <Text color="magenta">分析结论</Text>
          <Text>{answer}</Text>
        </Box>
      )}

      {history.length > 0 && (
        <Box flexDirection="column" marginBottom={1}>
          <Text dimColor>最近对话</Text>
          {history.slice(-3).map((item, idx) => (
            <Text key={`${idx}-${item.q}`} dimColor>
              Q: {item.q} | A: {item.a.slice(0, 80)}...
            </Text>
          ))}
        </Box>
      )}

      {isInteractive ? (
        <Box>
          <Text color={status === "thinking" ? "yellow" : "cyan"}>› </Text>
          <TextInput
            value={input}
            onChange={setInput}
            onSubmit={submit}
            placeholder="输入调研问题"
          />
        </Box>
      ) : (
        <Box>
          <Text color="yellow">
            当前环境不支持交互输入，请在本地 TTY 终端运行。
          </Text>
        </Box>
      )}

      <Box marginTop={1}>
        <Text dimColor>状态: {status}</Text>
      </Box>
    </Box>
  );
}

if (!process.stdin.isTTY) {
  process.env.INK_RAW_MODE = "0";
}
const isRawModeSupported =
  Boolean(process.stdin.isTTY) && process.env.INK_RAW_MODE !== "0";

render(<App />, { exitOnCtrlC: true, isRawModeSupported } as any);

