"use strict";
const electron = require("electron");
electron.contextBridge.exposeInMainWorld("electronAPI", {
  getBackendPort: () => electron.ipcRenderer.invoke("get-backend-port"),
  selectDirectory: () => electron.ipcRenderer.invoke("select-directory"),
  onBackendReady: (callback) => {
    const handler = (_event, port) => callback(port);
    electron.ipcRenderer.on("backend-ready", handler);
    return () => electron.ipcRenderer.removeListener("backend-ready", handler);
  }
});
