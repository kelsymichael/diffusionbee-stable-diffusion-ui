import { spawn, ChildProcess } from 'child_process'
import { join } from 'path'
import { app } from 'electron'
import net from 'net'

let backendProcess: ChildProcess | null = null
let backendPort = 8765

function findFreePort(): Promise<number> {
  return new Promise((resolve, reject) => {
    const server = net.createServer()
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address()
      if (addr && typeof addr === 'object') {
        const port = addr.port
        server.close(() => resolve(port))
      } else {
        reject(new Error('Could not find free port'))
      }
    })
    server.on('error', reject)
  })
}

async function waitForBackend(port: number, timeoutMs = 30000): Promise<void> {
  const start = Date.now()
  while (Date.now() - start < timeoutMs) {
    try {
      const response = await fetch(`http://127.0.0.1:${port}/health`)
      if (response.ok) return
    } catch {
      // Not ready yet
    }
    await new Promise((r) => setTimeout(r, 200))
  }
  throw new Error('Backend did not start within timeout')
}

export async function startBackend(): Promise<number> {
  backendPort = await findFreePort()

  const backendDir = app.isPackaged
    ? join(process.resourcesPath, 'backend')
    : join(__dirname, '../../..', 'backend')

  const pythonCmd = app.isPackaged ? join(backendDir, 'diffusionbee-backend') : 'python'
  const args = app.isPackaged
    ? []
    : [
        '-m',
        'uvicorn',
        'diffusionbee.main:app',
        '--host',
        '127.0.0.1',
        '--port',
        String(backendPort)
      ]

  backendProcess = spawn(pythonCmd, args, {
    cwd: backendDir,
    stdio: ['ignore', 'pipe', 'pipe'],
    env: { ...process.env }
  })

  backendProcess.stdout?.on('data', (data: Buffer) => {
    console.log('[backend]', data.toString().trim())
  })

  backendProcess.stderr?.on('data', (data: Buffer) => {
    console.error('[backend]', data.toString().trim())
  })

  backendProcess.on('exit', (code) => {
    console.log(`Backend exited with code ${code}`)
    backendProcess = null
  })

  await waitForBackend(backendPort)
  return backendPort
}

export function stopBackend(): void {
  if (!backendProcess) return

  backendProcess.kill('SIGTERM')

  setTimeout(() => {
    if (backendProcess) {
      backendProcess.kill('SIGKILL')
      backendProcess = null
    }
  }, 5000)
}

export function getBackendPort(): number {
  return backendPort
}
