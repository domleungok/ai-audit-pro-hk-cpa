import React, { useEffect, useRef, useState } from 'react';
import * as pdfjsLib from 'pdfjs-dist';
import pdfWorkerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url';
import { ZoomIn, ZoomOut, ExternalLink } from 'lucide-react';

pdfjsLib.GlobalWorkerOptions.workerSrc = pdfWorkerUrl;

export default function PdfHighlightViewer({ pdfUrl, highlights = [], focusedField, onSelectField }) {
  const canvasRef = useRef(null);
  const [scale, setScale] = useState(1.15);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    let renderTask = null;

    async function loadPdf() {
      if (!pdfUrl) return;
      setLoading(true);
      setError('');
      try {
        const res = await fetch(pdfUrl);
        if (!res.ok) throw new Error(`Failed to fetch PDF (HTTP ${res.status})`);
        const buf = await res.arrayBuffer();
        if (cancelled) return;
        const loadingTask = pdfjsLib.getDocument({ data: new Uint8Array(buf) });
        const pdf = await loadingTask.promise;
        if (cancelled) return;
        const page = await pdf.getPage(1);
        const viewport = page.getViewport({ scale });
        const canvas = canvasRef.current;
        if (!canvas || cancelled) return;
        const ctx = canvas.getContext('2d');
        const dpr = window.devicePixelRatio || 1;
        canvas.width = Math.floor(viewport.width * dpr);
        canvas.height = Math.floor(viewport.height * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        renderTask = page.render({ canvasContext: ctx, viewport });
        await renderTask.promise;
        if (!cancelled) setLoading(false);
      } catch (err) {
        if (!cancelled) {
          setError(err?.message || 'Unable to render PDF');
          setLoading(false);
        }
      }
    }

    loadPdf();
    return () => {
      cancelled = true;
      if (renderTask) {
        try {
          renderTask.cancel();
        } catch {
          // ignore
        }
      }
    };
  }, [pdfUrl, scale]);

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
        <span style={{ fontSize: 11.5, fontWeight: 700, color: '#334155' }}>
          Source Document Preview (AI Highlighted Fields)
        </span>
        <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={() => setScale((s) => Math.max(0.75, +(s - 0.15).toFixed(2)))}
            title="Zoom Out"
          >
            <ZoomOut size={13} />
          </button>
          <span style={{ fontFamily: 'var(--font-mono)', fontSize: 11, fontWeight: 600 }}>
            {Math.round(scale * 100)}%
          </span>
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={() => setScale((s) => Math.min(1.8, +(s + 0.15).toFixed(2)))}
            title="Zoom In"
          >
            <ZoomIn size={13} />
          </button>
          <a
            href={pdfUrl}
            target="_blank"
            rel="noreferrer"
            className="btn btn-outline btn-sm"
            title="Open Raw PDF in New Tab"
          >
            <ExternalLink size={12} /> PDF
          </a>
        </div>
      </div>

      <div className="pdf-stage">
        {error ? (
          <div style={{ padding: 20, color: '#be123c', fontWeight: 600 }}>{error}</div>
        ) : (
          <div className="pdf-canvas-wrapper">
            <canvas ref={canvasRef} />
            {loading && (
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  background: 'rgba(255,255,255,0.85)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 12,
                  fontWeight: 600,
                  color: '#0f2537',
                }}
              >
                Rendering PDF Evidence…
              </div>
            )}
            {!loading &&
              highlights.map((hl) => {
                const isFocused = focusedField === hl.field;
                return (
                  <div
                    key={hl.field}
                    className={`pdf-highlight-box ${hl.color || 'emerald'} ${isFocused ? 'focused' : ''}`}
                    style={{
                      left: `${hl.x}%`,
                      top: `${hl.y}%`,
                      width: `${hl.w}%`,
                      height: `${hl.h}%`,
                      boxShadow: isFocused ? '0 0 0 3px rgba(15, 37, 55, 0.35)' : undefined,
                    }}
                    onClick={() => onSelectField?.(hl.field)}
                    title={`${hl.field}: ${hl.value}`}
                  >
                    <span className="pdf-highlight-tag">{hl.field}</span>
                  </div>
                );
              })}
          </div>
        )}
      </div>
    </div>
  );
}
