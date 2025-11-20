export interface BoundingBox {
  id: string;
  type: 'table' | 'chart' | 'text';
  coordinates: {
    x: number;
    y: number;
    width: number;
    height: number;
  };
  page: number;
  label?: string;
}

export interface ExtractedData {
  rows: Array<Record<string, any>>;
  columns: Array<{ field: string; headerName: string }>;
  metadata: {
    page: number;
    regionId: string;
  };
  errors?: Array<{
    row: number;
    column: string;
    reason: string;
    severity: 'warning' | 'error';
  }>;
}

export interface DocumentFile {
  id: string;
  file: File;
  status: 'uploading' | 'processing' | 'complete' | 'error';
  progress: number;
  previewUrl?: string;
}

export interface SummaryInsight {
  id: string;
  type: 'trend' | 'anomaly' | 'summary';
  content: string;
  relatedRegionId?: string;
}
