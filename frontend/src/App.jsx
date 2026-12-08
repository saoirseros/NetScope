import { useState } from 'react'

function App() {
  const [hostname, setHostname] = useState('localhost')
  const [port, setPort] = useState('8000')
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setReport(null)

    const normalizedHostname = hostname.trim()
    const portNumber = Number(port)
    if (!normalizedHostname) {
      setError('Enter a hostname to check.')
      return
    }
    if (!Number.isInteger(portNumber) || portNumber < 1 || portNumber > 65535) {
      setError('Enter a port between 1 and 65535.')
      return
    }

    const query = new URLSearchParams({
      hostname: normalizedHostname,
      port: String(portNumber),
    })

    setIsLoading(true)
    try {
      const response = await fetch(`/api/diagnostics/report?${query}`)
      let payload
      try {
        payload = await response.json()
      } catch {
        throw new Error(`The API returned an unreadable response (HTTP ${response.status}).`)
      }

      if (!response.ok) {
        const detail =
          typeof payload.detail === 'string'
            ? payload.detail
            : `The request failed with HTTP ${response.status}.`
        throw new Error(detail)
      }

      if (!Array.isArray(payload.resolved_addresses) || !payload.tcp) {
        throw new Error('The API response did not contain a complete diagnostic report.')
      }
      setReport(payload)
    } catch (requestError) {
      setError(
        requestError instanceof TypeError
          ? 'Could not reach the API. Start the FastAPI server on port 8000 and try again.'
          : requestError instanceof Error
            ? requestError.message
            : 'An unexpected error occurred.',
      )
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#080d17] text-slate-100">
      <header className="border-b border-white/10">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-5 sm:px-8">
          <a className="flex items-center gap-3" href="/" aria-label="NetScope home">
            <span className="grid size-10 place-items-center rounded-xl bg-cyan-300/10 text-cyan-200 ring-1 ring-cyan-200/20">
              <svg
                aria-hidden="true"
                className="size-5"
                fill="none"
                viewBox="0 0 24 24"
              >
                <path
                  d="M3 12h4l3-8 4 16 3-8h4"
                  stroke="currentColor"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth="1.8"
                />
              </svg>
            </span>
            <span>
              <span className="block text-sm font-semibold tracking-[0.16em] text-white">
                NETSCOPE
              </span>
              <span className="block text-xs text-slate-500">Network diagnostics</span>
            </span>
          </a>
          <span className="inline-flex items-center gap-2 rounded-full border border-emerald-300/20 bg-emerald-300/5 px-3 py-1.5 text-xs font-medium text-emerald-200">
            <span className="size-1.5 rounded-full bg-emerald-300" />
            LOCAL ENVIRONMENT
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-5 py-12 sm:px-8 sm:py-16">
        <section className="mb-10 max-w-3xl">
          <p className="mb-4 text-xs font-semibold tracking-[0.22em] text-cyan-200 uppercase">
            Visibility, one check at a time
          </p>
          <h1 className="text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            Understand what your network can reach.
          </h1>
          <p className="mt-5 max-w-2xl text-base leading-7 text-slate-400">
            Resolve one hostname and check one TCP port. NetScope brings both
            results together so you can troubleshoot connectivity with context.
          </p>
        </section>

        <section className="grid gap-5 lg:grid-cols-[minmax(0,0.9fr)_minmax(0,1.1fr)]">
          <form
            className="rounded-2xl border border-white/10 bg-slate-900/70 p-6 shadow-2xl shadow-black/20 sm:p-8"
            onSubmit={handleSubmit}
          >
            <div className="mb-7">
              <h2 className="text-lg font-semibold text-white">Run a diagnostic</h2>
              <p className="mt-1 text-sm text-slate-400">
                Provide one hostname and one port.
              </p>
            </div>

            <label className="mb-2 block text-sm font-medium text-slate-300" htmlFor="hostname">
              Hostname
            </label>
            <input
              autoComplete="off"
              className="mb-5 w-full rounded-lg border border-white/10 bg-[#0b1220] px-4 py-3 text-white outline-none transition placeholder:text-slate-600 focus:border-cyan-300/60 focus:ring-2 focus:ring-cyan-300/10"
              id="hostname"
              maxLength={253}
              onChange={(event) => setHostname(event.target.value)}
              placeholder="localhost"
              spellCheck="false"
              value={hostname}
            />

            <label className="mb-2 block text-sm font-medium text-slate-300" htmlFor="port">
              TCP port
            </label>
            <input
              className="mb-6 w-full rounded-lg border border-white/10 bg-[#0b1220] px-4 py-3 text-white outline-none transition focus:border-cyan-300/60 focus:ring-2 focus:ring-cyan-300/10"
              id="port"
              max="65535"
              min="1"
              onChange={(event) => setPort(event.target.value)}
              type="number"
              value={port}
            />

            <button
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-cyan-300 px-4 py-3 font-semibold text-slate-950 transition hover:bg-cyan-200 disabled:cursor-wait disabled:opacity-60"
              disabled={isLoading}
              type="submit"
            >
              {isLoading ? 'Checking...' : 'Run diagnostic'}
              {!isLoading && (
                <svg aria-hidden="true" className="size-4" fill="none" viewBox="0 0 20 20">
                  <path
                    d="M4 10h12m-5-5 5 5-5 5"
                    stroke="currentColor"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth="1.7"
                  />
                </svg>
              )}
            </button>
            <p className="mt-4 text-xs leading-5 text-slate-500">
              Only check systems and networks you own or are authorized to test.
            </p>
          </form>

          <div aria-live="polite" className="min-h-80">
            {isLoading ? (
              <div className="flex h-full min-h-80 flex-col items-center justify-center rounded-2xl border border-white/10 bg-slate-900/40 p-8 text-center">
                <span className="mb-4 size-8 animate-spin rounded-full border-2 border-cyan-300/20 border-t-cyan-300" />
                <p className="font-medium text-white">Checking the hostname and port</p>
                <p className="mt-2 text-sm text-slate-500">Waiting for the local API response.</p>
              </div>
            ) : error ? (
              <div className="rounded-2xl border border-rose-300/20 bg-rose-300/5 p-6 sm:p-8">
                <p className="text-xs font-semibold tracking-[0.18em] text-rose-200 uppercase">
                  Diagnostic could not complete
                </p>
                <p className="mt-3 text-sm leading-6 text-rose-100">{error}</p>
              </div>
            ) : report ? (
              <div className="space-y-5">
                <div
                  className={`rounded-2xl border p-6 sm:p-8 ${
                    report.tcp.reachable
                      ? 'border-emerald-300/20 bg-emerald-300/5'
                      : 'border-amber-300/20 bg-amber-300/5'
                  }`}
                >
                  <p className="text-xs font-semibold tracking-[0.18em] text-slate-400 uppercase">
                    TCP connectivity
                  </p>
                  <div className="mt-4 flex flex-wrap items-center justify-between gap-4">
                    <div>
                      <p className="text-2xl font-semibold text-white">
                        {report.tcp.reachable ? 'Reachable' : 'Not reachable'}
                      </p>
                      <p className="mt-1 text-sm text-slate-400">
                        {report.hostname}:{report.tcp.port}
                      </p>
                    </div>
                    <span
                      className={`rounded-full px-3 py-1.5 text-xs font-semibold ${
                        report.tcp.reachable
                          ? 'bg-emerald-300/10 text-emerald-200'
                          : 'bg-amber-300/10 text-amber-200'
                      }`}
                    >
                      {report.tcp.reachable ? 'CONNECTED' : 'NO CONNECTION'}
                    </span>
                  </div>
                  <div className="mt-6 grid grid-cols-2 gap-3 border-t border-white/10 pt-5">
                    <div>
                      <p className="text-xs text-slate-500">Elapsed time</p>
                      <p className="mt-1 font-mono text-sm text-slate-200">
                        {report.tcp.latency_ms.toFixed(2)} ms
                      </p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-500">Result</p>
                      <p className="mt-1 text-sm text-slate-200">
                        {report.tcp.error ?? 'Connection succeeded'}
                      </p>
                    </div>
                  </div>
                </div>

                <div className="rounded-2xl border border-white/10 bg-slate-900/70 p-6 sm:p-8">
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <p className="text-xs font-semibold tracking-[0.18em] text-slate-400 uppercase">
                        DNS resolution
                      </p>
                      <p className="mt-2 text-sm text-slate-300">{report.hostname}</p>
                    </div>
                    <span className="text-xs text-slate-500">
                      {report.resolved_addresses.length} address
                      {report.resolved_addresses.length === 1 ? '' : 'es'}
                    </span>
                  </div>
                  <ul className="mt-5 space-y-2">
                    {report.resolved_addresses.map((address) => (
                      <li
                        className="rounded-lg border border-white/5 bg-[#0b1220] px-4 py-3 font-mono text-sm text-cyan-100"
                        key={address}
                      >
                        {address}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            ) : (
              <div className="flex h-full min-h-80 flex-col justify-between rounded-2xl border border-dashed border-white/15 bg-slate-900/30 p-6 sm:p-8">
                <div>
                  <p className="text-xs font-semibold tracking-[0.18em] text-slate-500 uppercase">
                    Results
                  </p>
                  <h2 className="mt-4 text-xl font-semibold text-white">
                    Your report will appear here.
                  </h2>
                  <p className="mt-2 max-w-md text-sm leading-6 text-slate-400">
                    A single request checks DNS resolution and TCP connectivity,
                    then groups both results into one report.
                  </p>
                </div>
                <div className="mt-8 grid grid-cols-2 gap-3">
                  <div className="rounded-xl border border-white/5 bg-white/[0.03] p-4">
                    <p className="text-xs text-slate-500">Check 01</p>
                    <p className="mt-2 text-sm font-medium text-slate-200">DNS lookup</p>
                  </div>
                  <div className="rounded-xl border border-white/5 bg-white/[0.03] p-4">
                    <p className="text-xs text-slate-500">Check 02</p>
                    <p className="mt-2 text-sm font-medium text-slate-200">TCP connection</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </section>
      </main>

      <footer className="mx-auto max-w-6xl px-5 pb-8 text-xs text-slate-600 sm:px-8">
        NetScope local dashboard · Diagnostic requests are sent only when you submit the form.
      </footer>
    </div>
  )
}

export default App
