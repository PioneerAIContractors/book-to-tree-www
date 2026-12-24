/* /open#key: the link we send. The key is read from the address and dropped from it at once, so it is never
   left in the history; the book is then opened once (a ref, not state: StrictMode runs the effect twice). */
import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { ApiError } from "@/ApiError";
import { api } from "../api";
import Notice from "../Notice";
import { OPEN_FROM_LINK, OPENING, SOMETHING_WRONG } from "../copy";
import { useCustomerSession } from "../session";

export default function Open() {
  const { hash } = useLocation();
  const navigate = useNavigate();
  const { setOpen } = useCustomerSession();
  const [key] = useState(() => decodeURIComponent(hash.replace(/^#/, "")));
  const [problem, setProblem] = useState("");
  const started = useRef(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    if (!key) return;
    navigate({ pathname: "/open", hash: "" }, { replace: true });
    api.open(key).then(
      (book) => {
        setOpen(book);
        navigate(`/books/${book.uid}`, { replace: true });
      },
      (e) => setProblem(e instanceof ApiError ? e.message : SOMETHING_WRONG),
    );
  }, [key, navigate, setOpen]);

  if (!key) return <Notice text={OPEN_FROM_LINK} />;
  return <Notice text={problem || OPENING} />;
}
