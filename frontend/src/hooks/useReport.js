import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../services/api.js";

export default function useReport() {
  const { id } = useParams();
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id || id === "undefined" || id === "null") {
      setError("No report ID provided.");
      return;
    }
    let live = true;
    setReport(null);
    setError("");
    api.report(id)
      .then((r) => {
        if (!live) return;
        localStorage.setItem("ff_last_report", id);
        setReport(r);
      })
      .catch((e) => live && setError(e.message));
    return () => { live = false; };
  }, [id]);

  return { id, report, data: report?.data, error };
}
