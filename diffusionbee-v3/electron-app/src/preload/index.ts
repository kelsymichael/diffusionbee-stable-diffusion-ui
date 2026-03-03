import { contextBridge, ipcRenderer } from 'electron'

contextBridge.exposeInMainWorld('electronAPI', {
  getBackendPort: () => ipcRenderer.invoke('get-backend-port'),
  selectDirectory: () => ipcRenderer.invoke('select-directory'),
  onBackendReady: (callback: (port: number) => void) => {
    const handler = (_event: Electron.IpcRendererEvent, port: number) => callback(port)
    ipcRenderer.on('backend-ready', handler)
    return () => ipcRenderer.removeListener('backend-ready', handler)
  }
})
