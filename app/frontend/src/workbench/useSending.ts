/* One send at a time. A second tap while the first is on its way does nothing: the ref answers at once, before
   React draws again. `sending` lets the buttons show they are busy (aria-busy on their row, dimmed in
   workbench.css after a moment), which a slow phone connection needs: a button that does not answer gets tapped
   again, or reads as broken. */
import { useCallback, useRef, useState } from "react";

export function useSending() {
  const busy = useRef(false);
  const [sending, setSending] = useState(false);
  /** Claims the send; false when one is already on its way. */
  const claim = useCallback(() => {
    if (busy.current) return false;
    busy.current = true;
    setSending(true);
    return true;
  }, []);
  const release = useCallback(() => {
    busy.current = false;
    setSending(false);
  }, []);
  return { sending, claim, release };
}
