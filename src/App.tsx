import { useState } from 'react';
import { UploadZone } from './components/UploadZone';
import { SplitView } from './components/SplitView';
import { PDFViewer } from './components/PDFViewer';
import { DataGrid } from './components/DataGrid';
import { JSONViewer } from './components/JSONViewer';
import { SummaryWidget } from './components/SummaryWidget';
import { ExportButtons } from './components/ExportButtons';
import { MOCK_BOUNDING_BOXES, MOCK_EXTRACTED_DATA, MOCK_INSIGHTS } from './lib/mockData';
import type { ExtractedData } from './lib/types';
import { Layout, FileText, Table, Code } from 'lucide-react';
import styles from './App.module.css';

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [viewMode, setViewMode] = useState<'landing' | 'workspace'>('landing');
  const [rightPaneView, setRightPaneView] = useState<'grid' | 'json'>('grid');
  const [selectedRegionId, setSelectedRegionId] = useState<string | undefined>(undefined);
  const [highlightedRowIndex, setHighlightedRowIndex] = useState<number | undefined>(undefined);
  const [extractedData] = useState<ExtractedData>(MOCK_EXTRACTED_DATA);

  const handleUploadComplete = (uploadedFile: File) => {
    setFile(uploadedFile);
    setViewMode('workspace');
  };

  const handleRegionClick = (regionId: string) => {
    setSelectedRegionId(regionId);

    // Find corresponding row in data
    // In a real app, we'd map region IDs to row indices more robustly
    if (regionId === 'box-1') {
      setHighlightedRowIndex(0); // Demo mapping
    } else {
      setHighlightedRowIndex(undefined);
    }
  };

  const renderLeftPane = () => (
    file ? (
      <PDFViewer
        file={file}
        boundingBoxes={MOCK_BOUNDING_BOXES}
        selectedRegionId={selectedRegionId}
        onRegionClick={handleRegionClick}
      />
    ) : null
  );

  const renderRightPane = () => (
    <div className={styles.rightPaneContainer}>
      <div className={styles.tabs}>
        <div className={styles.tabGroup}>
          <button
            className={`${styles.tab} ${rightPaneView === 'grid' ? styles.activeTab : ''}`}
            onClick={() => setRightPaneView('grid')}
          >
            <Table size={16} />
            Grid View
          </button>
          <button
            className={`${styles.tab} ${rightPaneView === 'json' ? styles.activeTab : ''}`}
            onClick={() => setRightPaneView('json')}
          >
            <Code size={16} />
            JSON View
          </button>
        </div>
      </div>

      <div className={styles.contentArea}>
        <div className={styles.mainContent}>
          {rightPaneView === 'grid' ? (
            <DataGrid
              data={extractedData}
              highlightedRowIndex={highlightedRowIndex}
            />
          ) : (
            <JSONViewer data={extractedData} />
          )}
        </div>
        <div className={styles.summaryPanel}>
          <SummaryWidget insights={MOCK_INSIGHTS} />
        </div>
      </div>
    </div>
  );

  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <div className={styles.logo}>
          <Layout className={styles.logoIcon} />
          <h1 className={styles.title}>DataExtractor<span className={styles.highlight}>Pro</span></h1>
        </div>

        {viewMode === 'workspace' && (
          <div className={styles.actions}>
            <div className={styles.fileInfo}>
              <FileText size={16} />
              <span>{file?.name}</span>
            </div>
            <div className={styles.divider} />
            <ExportButtons data={extractedData} />
          </div>
        )}
      </header>

      <main className={styles.main}>
        {viewMode === 'landing' ? (
          <div className={styles.landing}>
            <div className={styles.hero}>
              <h2 className={styles.heroTitle}>
                Transform Documents into <br />
                <span className={styles.gradientText}>Actionable Data</span>
              </h2>
              <p className={styles.heroSubtitle}>
                Upload PDFs or images. Verify extraction visually. Export clean data.
              </p>
            </div>
            <UploadZone onUploadComplete={handleUploadComplete} />

            <div className={styles.features}>
              <div className={styles.featureCard}>
                <div className={styles.featureIcon}>1</div>
                <h3>Upload</h3>
                <p>Drag & drop complex reports</p>
              </div>
              <div className={styles.featureCard}>
                <div className={styles.featureIcon}>2</div>
                <h3>Extract</h3>
                <p>AI identifies tables & charts</p>
              </div>
              <div className={styles.featureCard}>
                <div className={styles.featureIcon}>3</div>
                <h3>Verify</h3>
                <p>Visual side-by-side check</p>
              </div>
              <div className={styles.featureCard}>
                <div className={styles.featureIcon}>4</div>
                <h3>Export</h3>
                <p>Download clean Excel/JSON</p>
              </div>
            </div>
          </div>
        ) : (
          <SplitView
            leftPane={renderLeftPane()}
            rightPane={renderRightPane()}
            initialLeftWidth={45}
          />
        )}
      </main>
    </div>
  );
}

export default App;
