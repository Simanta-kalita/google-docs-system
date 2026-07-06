import { useEffect, useState } from "react";
import * as Y from "yjs";
import { WebsocketProvider } from "y-websocket";

export const useYjsSync = (documentId, serverUrl) => {
  const [synced, setSynced] = useState(false);

  // 1. Use state instead of refs so React tracks their creation
  const [ydoc, setYdoc] = useState(null);
  const [provider, setProvider] = useState(null);

  useEffect(() => {
    // 2. Instantiate them inside the effect
    const doc = new Y.Doc();
    const wsProvider = new WebsocketProvider(serverUrl, documentId, doc);

    wsProvider.on("status", (event) => {
      setSynced(event.status === "connected");
    });

    // 3. Save them to state (this triggers the re-render!)
    setYdoc(doc);
    setProvider(wsProvider);

    return () => {
      wsProvider.destroy();
      doc.destroy();
    };
  }, [documentId, serverUrl]);

  return { ydoc, provider, synced };
};
