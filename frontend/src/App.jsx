import React, { useCallback, useEffect, useRef, useState } from 'react';
import { api } from './api';
import Sidebar from './components/Sidebar';
import TopBar from './components/TopBar';
import DropzoneView from './components/DropzoneView';
import EvidenceVouchingDrawer from './components/EvidenceVouchingDrawer';
import PartnerQCModal from './components/PartnerQCModal';
import PartnerSignOffModal from './components/PartnerSignOffModal';
import NewEngagementModal from './components/NewEngagementModal';
import OutputsModal from './components/OutputsModal';
import ClientPortfolioView from './components/ClientPortfolioView';
import IndexSchedule from './components/schedules/IndexSchedule';
import B1AMLCompliance from './components/schedules/B1AMLCompliance';
import C3PlanningMemo from './components/schedules/C3PlanningMemo';
import C8Materiality from './components/schedules/C8Materiality';
import A4BalanceSheet from './components/schedules/A4BalanceSheet';
import A41ProfitLoss from './components/schedules/A41ProfitLoss';
import A3Adjustments from './components/schedules/A3Adjustments';
import A31UnadjustedSUM from './components/schedules/A31UnadjustedSUM';
import A2ProfitsTax from './components/schedules/A2ProfitsTax';
import A21TaxCompliance from './components/schedules/A21TaxCompliance';
import GenericLeadSchedule from './components/schedules/GenericLeadSchedule';
import L71UnrecordedLiab from './components/schedules/L71UnrecordedLiab';
import L8DirectorAccount from './components/schedules/L8DirectorAccount';
import P1TaxPayable from './components/schedules/P1TaxPayable';
import O1Statutory from './components/schedules/O1Statutory';
import RAConcentration from './components/schedules/RAConcentration';
import RA1Vouching from './components/schedules/RA1Vouching';
import RA2CutOff from './components/schedules/RA2CutOff';
import QExpenses from './components/schedules/QExpenses';
import RPTSchedule from './components/schedules/RPTSchedule';

const VOUCH_WPS = new Set(['RA-1', 'J2', 'K1']);

export default function App() {
  const [engagements, setEngagements] = useState([]);
  const [activeEngId, setActiveEngId] = useState(() => {
    try {
      return new URLSearchParams(window.location.search).get('eng') || '';
    } catch {
      return '';
    }
  });
  const [engagement, setEngagement] = useState(null);
  const [activeView, setActiveView] = useState('INDEX');
  const [saving, setSaving] = useState(false);
  const [vouchTarget, setVouchTarget] = useState(null);
  const [showQCModal, setShowQCModal] = useState(false);
  const [showSignOffModal, setShowSignOffModal] = useState(false);
  const [showNewModal, setShowNewModal] = useState(false);
  const [newModalParent, setNewModalParent] = useState(null);
  const [showOutputsModal, setShowOutputsModal] = useState(false);
  const [toast, setToast] = useState('');

  const saveTimerRef = useRef(null);
  const toastTimerRef = useRef(null);

  const showToast = useCallback((msg) => {
    setToast(msg);
    if (toastTimerRef.current) clearTimeout(toastTimerRef.current);
    toastTimerRef.current = setTimeout(() => setToast(''), 3400);
  }, []);

  const refreshList = useCallback(async (selectId) => {
    const res = await api.listEngagements();
    const list = res.engagements || [];
    setEngagements(list);
    if (selectId) {
      setActiveEngId(selectId);
    } else if (list.length) {
      setActiveEngId((prev) => (prev && list.some((e) => e.id === prev) ? prev : list[0].id));
    }
  }, []);

  const loadEngagement = useCallback(async (id) => {
    if (!id) return;
    const full = await api.getEngagement(id);
    setEngagement(full);
    setVouchTarget(null);
  }, []);

  useEffect(() => {
    refreshList();
  }, [refreshList]);

  useEffect(() => {
    if (activeEngId) loadEngagement(activeEngId);
  }, [activeEngId, loadEngagement]);

  // Keep open vouchTarget synced when engagement updates
  useEffect(() => {
    if (!vouchTarget || !engagement) return;
    const keyMap = { 'RA-1': 'ra_1', J2: 'j2', K1: 'k1' };
    const sk = keyMap[vouchTarget.wpRef];
    if (!sk) return;
    const updatedRow = engagement.computed?.[sk]?.rows?.find((r) => r.id === vouchTarget.row.id);
    if (updatedRow) {
      setVouchTarget((prev) => (prev ? { ...prev, row: updatedRow } : null));
    }
  }, [engagement]);

  const handleSelectView = (viewId) => {
    setActiveView(viewId);
    if (!VOUCH_WPS.has(viewId)) {
      setVouchTarget(null);
    }
  };

  const handleUpdateData = useCallback(
    (mutator) => {
      setEngagement((prev) => {
        if (!prev) return prev;
        const cloned = structuredClone(prev.data);
        mutator(cloned);

        if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
        setSaving(true);
        saveTimerRef.current = setTimeout(async () => {
          try {
            const updated = await api.updateEngagement(prev.id, cloned, prev.title);
            setEngagement(updated);
          } catch (err) {
            showToast(`Save error: ${err.message}`);
          } finally {
            setSaving(false);
          }
        }, 280);

        return { ...prev, data: cloned };
      });
    },
    [showToast]
  );

  const handleRunQC = async () => {
    if (!engagement) return;
    const refreshed = await api.runQCReview(engagement.id);
    setEngagement(refreshed);
    setShowQCModal(true);
  };

  const handleAutoFix = async (ruleId) => {
    if (!engagement) return;
    const updated = await api.autoFixQC(engagement.id, ruleId);
    setEngagement(updated);
    showToast(updated.remediation_message || `Remediated ${ruleId}`);
    refreshList(engagement.id);
  };

  const handleConfirmVouch = async (payload) => {
    if (!engagement) return;
    const updated = await api.confirmVouch(engagement.id, payload);
    setEngagement(updated);
    showToast('Vouching confirmed: Yes / Yes / Yes populated & saved.');
  };

  const handleUploadRowEvidence = async (wpRef, rowId, file) => {
    if (!engagement) return;
    const updated = await api.uploadRowEvidence(engagement.id, wpRef, rowId, file);
    setEngagement(updated);
    showToast(`Attached ${file.name} to ${wpRef}`);
  };

  const handleIngestFiles = async (files) => {
    if (!engagement) return;
    const updated = await api.bulkIngest(engagement.id, files);
    setEngagement(updated);
    showToast(`Ingested ${files.length} file(s) and updated working papers.`);
  };

  const handleSampleIngest = async () => {
    if (!engagement) return;
    const updated = await api.sampleIngest(engagement.id);
    setEngagement(updated);
    showToast('Ingested 3 sample HK client documents (Sales Invoice PDF, Corporate Bank Statement PDF, NAR1 PDF).');
  };

  const handleSignOff = async (payload) => {
    if (!engagement) return;
    const updated = await api.signOff(engagement.id, payload);
    setEngagement(updated);
    setShowSignOffModal(false);
    showToast(`Signed off by ${payload.partner_name} (${payload.pc_no}).`);
    refreshList(engagement.id);
  };

  const handleReset = async () => {
    if (!engagement) return;
    const updated = await api.resetEngagement(engagement.id);
    setEngagement(updated);
    setVouchTarget(null);
    showToast('Reset engagement to initial state.');
  };

  const handleCreateEngagement = async (payload) => {
    const created = await api.createEngagement(payload);
    await refreshList(created.id);
    setEngagement(created);
    setActiveView('DROPZONE');
    showToast(`Created engagement: ${created.title}`);
  };

  const handleCommitTranslated = async (analysisId, mappingOverrides) => {
    const created = await api.commitTranslatedWorkbook(analysisId, mappingOverrides);
    await refreshList(created.id);
    setEngagement(created);
    setActiveView('INDEX');
    showToast(`Translated & launched balanced audit engagement: ${created.title}`);
  };

  const renderMainContent = () => {
    if (!engagement) {
      return (
        <div style={{ padding: 60, textAlign: 'center', color: '#64748b', fontWeight: 600 }}>
          Loading AI-APM Working Paper Binder…
        </div>
      );
    }

    switch (activeView) {
      case 'CLIENTS':
        return (
          <ClientPortfolioView
            engagements={engagements}
            activeEngId={activeEngId}
            onSelectEngagement={(id) => {
              setActiveEngId(id);
              setActiveView('INDEX');
              setVouchTarget(null);
            }}
            onOpenNewClient={() => {
              setNewModalParent(null);
              setShowNewModal(true);
            }}
            onAddSubsidiary={(parentEng) => {
              setNewModalParent(parentEng);
              setShowNewModal(true);
            }}
          />
        );
      case 'DROPZONE':
        return (
          <DropzoneView
            engagement={engagement}
            onIngestFiles={handleIngestFiles}
            onSampleIngest={handleSampleIngest}
            onCommitTranslated={handleCommitTranslated}
            onJumpWP={handleSelectView}
          />
        );
      case 'INDEX':
        return (
          <IndexSchedule
            engagement={engagement}
            onJumpWP={handleSelectView}
            onRunQC={handleRunQC}
            onAutoFix={handleAutoFix}
          />
        );
      case 'B1-B4':
        return (
          <B1AMLCompliance
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'C3':
        return (
          <C3PlanningMemo
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'C8':
        return (
          <C8Materiality
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'A4':
        return (
          <A4BalanceSheet
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
            onAutoFix={handleAutoFix}
          />
        );
      case 'A4-1':
        return (
          <A41ProfitLoss
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'A3':
        return (
          <A3Adjustments
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'A3-1':
        return (
          <A31UnadjustedSUM
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'A2':
        return (
          <A2ProfitsTax
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'A2-1':
        return (
          <A21TaxCompliance
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'J2':
      case 'J3':
      case 'J4':
      case 'K1':
      case 'L7':
      case 'L6':
      case 'L4':
        return (
          <GenericLeadSchedule
            wpId={activeView}
            engagement={engagement}
            onUpdateData={handleUpdateData}
            selectedVouchRowId={vouchTarget?.row?.id}
            onSelectVouchRow={(wpRef, row) => setVouchTarget({ wpRef, row })}
          />
        );
      case 'L7-1':
        return (
          <L71UnrecordedLiab
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'L8':
        return (
          <L8DirectorAccount
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'P1':
        return (
          <P1TaxPayable
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'O1':
        return <O1Statutory engagement={engagement} onUpdateData={handleUpdateData} />;
      case 'RA':
        return (
          <RAConcentration
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'RA-1':
        return (
          <RA1Vouching
            engagement={engagement}
            onUpdateData={handleUpdateData}
            selectedVouchRowId={vouchTarget?.row?.id}
            onSelectVouchRow={(wpRef, row) => setVouchTarget({ wpRef, row })}
          />
        );
      case 'RA-2':
        return (
          <RA2CutOff
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onAutoFix={handleAutoFix}
          />
        );
      case 'Q1-Q5':
        return (
          <QExpenses
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
          />
        );
      case 'RPT':
        return (
          <RPTSchedule
            engagement={engagement}
            onUpdateData={handleUpdateData}
            onJumpWP={handleSelectView}
            onAutoFix={handleAutoFix}
          />
        );
      default:
        return null;
    }
  };

  return (
    <div className="app-shell">
      <Sidebar
        engagements={engagements}
        activeEngId={activeEngId}
        onSelectEngagement={(id) => {
          setActiveEngId(id);
          setVouchTarget(null);
          try {
            const url = new URL(window.location.href);
            url.searchParams.set('eng', id);
            window.history.replaceState({}, '', url.toString());
          } catch {
            // ignore
          }
        }}
        onOpenNewModal={() => {
          setNewModalParent(null);
          setShowNewModal(true);
        }}
        onOpenOutputs={() => setShowOutputsModal(true)}
        activeView={activeView}
        onSelectView={handleSelectView}
        qc={engagement?.qc}
      />

      <div className="main-column">
        <TopBar
          engagement={engagement}
          saving={saving}
          onRunQC={handleRunQC}
          onOpenSignOff={() => setShowSignOffModal(true)}
          onOpenOutputs={() => setShowOutputsModal(true)}
          onReset={handleReset}
        />

        <div className="workspace-body">
          <main className="wp-canvas">{renderMainContent()}</main>

          {vouchTarget && engagement && (
            <EvidenceVouchingDrawer
              engagementId={engagement.id}
              vouchTarget={vouchTarget}
              onClose={() => setVouchTarget(null)}
              onConfirmVouch={handleConfirmVouch}
              onUploadEvidence={handleUploadRowEvidence}
            />
          )}
        </div>
      </div>

      {showQCModal && engagement && (
        <PartnerQCModal
          qc={engagement.qc}
          onClose={() => setShowQCModal(false)}
          onJumpWP={handleSelectView}
          onAutoFix={handleAutoFix}
          onProceedSignOff={() => setShowSignOffModal(true)}
        />
      )}

      {showSignOffModal && engagement && (
        <PartnerSignOffModal
          engagement={engagement}
          onClose={() => setShowSignOffModal(false)}
          onSubmitSignOff={handleSignOff}
        />
      )}

      {showOutputsModal && engagement && (
        <OutputsModal
          engagement={engagement}
          onClose={() => setShowOutputsModal(false)}
          onOpenSignOff={() => setShowSignOffModal(true)}
        />
      )}

      {showNewModal && (
        <NewEngagementModal
          engagements={engagements}
          defaultParent={newModalParent}
          onClose={() => {
            setShowNewModal(false);
            setNewModalParent(null);
          }}
          onCreate={handleCreateEngagement}
        />
      )}

      {toast && <div className="toast">{toast}</div>}
    </div>
  );
}
