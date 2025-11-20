import type { BoundingBox, ExtractedData, SummaryInsight } from './types';

export const MOCK_BOUNDING_BOXES: BoundingBox[] = [
    {
        id: 'box-1',
        type: 'table',
        coordinates: { x: 10, y: 20, width: 80, height: 30 },
        page: 1,
        label: 'Financial Summary Table'
    },
    {
        id: 'box-2',
        type: 'chart',
        coordinates: { x: 10, y: 55, width: 40, height: 25 },
        page: 1,
        label: 'Revenue Trend'
    },
    {
        id: 'box-3',
        type: 'text',
        coordinates: { x: 55, y: 55, width: 35, height: 25 },
        page: 1,
        label: 'Executive Summary'
    }
];

export const MOCK_EXTRACTED_DATA: ExtractedData = {
    columns: [
        { field: 'category', headerName: 'Category' },
        { field: 'q1', headerName: 'Q1 2024' },
        { field: 'q2', headerName: 'Q2 2024' },
        { field: 'growth', headerName: 'Growth %' }
    ],
    rows: [
        { category: 'Software Licenses', q1: 125000, q2: 145000, growth: 16.0 },
        { category: 'Consulting Services', q1: 85000, q2: 92000, growth: 8.2 },
        { category: 'Hardware Sales', q1: 45000, q2: 42000, growth: -6.7 },
        { category: 'Maintenance', q1: 25000, q2: null, growth: null }, // Intentionally missing for error demo
        { category: 'Training', q1: 15000, q2: 18000, growth: 20.0 }
    ],
    metadata: {
        page: 1,
        regionId: 'box-1'
    },
    errors: [
        {
            row: 3,
            column: 'q2',
            reason: 'Missing value detected',
            severity: 'error'
        }
    ]
};

export const MOCK_INSIGHTS: SummaryInsight[] = [
    {
        id: 'insight-1',
        type: 'summary',
        content: 'Total revenue increased by 12% quarter-over-quarter, driven primarily by strong Software License sales.',
        relatedRegionId: 'box-3'
    },
    {
        id: 'insight-2',
        type: 'trend',
        content: 'Hardware Sales showed a slight decline of 6.7%, consistent with market trends.',
        relatedRegionId: 'box-2'
    },
    {
        id: 'insight-3',
        type: 'anomaly',
        content: 'Missing data point detected for Maintenance revenue in Q2.',
        relatedRegionId: 'box-1'
    }
];
