import { useCallback, useRef, useState } from "react";
import ComplaintForm from "./components/ComplaintForm";
import CopilotChat from "./components/CopilotChat";
import { EMPTY_FORM, EMPTY_RISK } from "./constants";
import { sendChatMessage, uploadDocument, commitComplaint } from "./api";
import "./app-layout.css";

const INITIAL_MESSAGE = {
  id: "welcome",
  role: "assistant",
  content:
    "Ready to process new complaints. You can paste the raw email from the customer, or upload a PDF of the complaint report. I will extract the data and run the initial risk assessment.",
};

let idCounter = 1;
function nextId() {
  idCounter += 1;
  return `m-${idCounter}`;
}

export default function App() {
  const [form, setForm] = useState(EMPTY_FORM);
  const [risk, setRisk] = useState(EMPTY_RISK);
  const [status, setStatus] = useState("pending_triage");
  const [messages, setMessages] = useState([INITIAL_MESSAGE]);
  const [changedFields, setChangedFields] = useState([]);
  const [loading, setLoading] = useState(false);
  const [committing, setCommitting] = useState(false);
  const highlightTimer = useRef(null);

  const applyResult = useCallback((result) => {
    setForm(result.form);
    setRisk(result.risk_assessment);
    setStatus(result.status);
    setChangedFields(result.changed_fields || []);

    if (highlightTimer.current) clearTimeout(highlightTimer.current);
    highlightTimer.current = setTimeout(() => setChangedFields([]), 5000);

    setMessages((prev) => [...prev, { id: nextId(), role: "assistant", content: result.reply }]);
  }, []);

  const pushErrorMessage = useCallback((err) => {
    setMessages((prev) => [
      ...prev,
      {
        id: nextId(),
        role: "assistant",
        content: `Something went wrong talking to the backend: ${err.message}. Make sure the FastAPI server is running and GEMINI_API_KEY is set.`,
      },
    ]);
  }, []);

  const handleSendMessage = useCallback(
    async (text) => {
      setMessages((prev) => [...prev, { id: nextId(), role: "user", content: text }]);
      setLoading(true);
      try {
        const history = messages.slice(-8).map((m) => ({ role: m.role, content: m.content || "" }));
        const result = await sendChatMessage(text, form, risk, history);
        applyResult(result);
      } catch (err) {
        pushErrorMessage(err);
      } finally {
        setLoading(false);
      }
    },
    [form, risk, messages, applyResult, pushErrorMessage]
  );

  const handleUploadFile = useCallback(
    async (file) => {
      setMessages((prev) => [
        ...prev,
        { id: nextId(), role: "user", content: "", attachment: { name: file.name } },
      ]);
      setLoading(true);
      try {
        const result = await uploadDocument(file, form, risk);
        applyResult(result);
      } catch (err) {
        pushErrorMessage(err);
      } finally {
        setLoading(false);
      }
    },
    [form, risk, applyResult, pushErrorMessage]
  );

  const handleCommit = useCallback(async () => {
    setCommitting(true);
    try {
      const res = await commitComplaint(form, risk);
      setMessages((prev) => [
        ...prev,
        {
          id: nextId(),
          role: "assistant",
          content: `Committed to the QMS ledger as ${res.record_id}. Ready for a new complaint whenever you are.`,
        },
      ]);
      setForm(EMPTY_FORM);
      setRisk(EMPTY_RISK);
      setStatus("pending_triage");
      setChangedFields([]);
    } catch (err) {
      pushErrorMessage(err);
    } finally {
      setCommitting(false);
    }
  }, [form, risk, pushErrorMessage]);

  return (
    <div className="app-shell">
      <ComplaintForm
        form={form}
        risk={risk}
        status={status}
        changedFields={changedFields}
        onCommit={handleCommit}
        committing={committing}
      />
      <CopilotChat
        messages={messages}
        onSendMessage={handleSendMessage}
        onUploadFile={handleUploadFile}
        loading={loading}
      />
    </div>
  );
}
