import { create } from 'zustand';

export interface WorkerInfo {
  name: string;
  department: string;
  role: string;
  description: string;
  skills: string[];
  status: 'active' | 'syncing' | 'idle';
  load: string;
}

export interface DepartmentInfo {
  name: string;
  color: string;
  tagline: string;
  description: string;
  workers: WorkerInfo[];
}

export const DEPARTMENTS_DATA: Record<string, DepartmentInfo> = {
  Sales: {
    name: 'Sales',
    color: '#7C93FF',
    tagline: 'Autonomous Pipeline & Deal Intelligence',
    description: 'Deploys autonomous lead discovery, signal-driven prospecting, and multi-channel outreach workflows.',
    workers: [
      {
        name: 'Lead Scraper',
        department: 'Sales',
        role: 'Prospect Discovery Engine',
        description: 'Synthesizes enterprise account profiles matching target criteria and ICP firmographics.',
        skills: ['parse_dom', 'extract_schema', 'rate_limiter', 'enrich_company'],
        status: 'active',
        load: '88% load'
      },
      {
        name: 'Outbound Drafter',
        department: 'Sales',
        role: 'Executive Copywriter',
        description: 'Synthesizes account intelligence into tailored 3-sentence executive outreach emails.',
        skills: ['context_inject', 'llm_generate', 'sentiment_check', 'token_stream'],
        status: 'active',
        load: '74% load'
      },
      {
        name: 'Pipeline Scorer',
        department: 'Sales',
        role: 'Close Probability Scorer',
        description: 'Scores leads 1-10 on close probability given ICP fit, stakeholder title, and copy relevance.',
        skills: ['scoring_heuristic', 'crm_sync', 'anomaly_detector'],
        status: 'active',
        load: '65% load'
      }
    ]
  },
  Marketing: {
    name: 'Marketing',
    color: '#F2A65A',
    tagline: 'Campaign Synthesis & Channel Optimization',
    description: 'Generates cross-platform cohorts, tailored copy matrices, and optimal media channel allocations.',
    workers: [
      {
        name: 'Audience Modeler',
        department: 'Marketing',
        role: 'Target Cohort Segmenter',
        description: 'Segments target ICP into high-conversion cohorts with core pain-point identification.',
        skills: ['cohort_clustering', 'intent_mapping', 'identity_resolution'],
        status: 'active',
        load: '78% load'
      },
      {
        name: 'Copy Matrix Generator',
        department: 'Marketing',
        role: 'Multi-Channel Creative Engine',
        description: 'Produces tailored copy variants across email, social, and search ad channels.',
        skills: ['copy_matrix', 'multivariate_eval', 'creatives_generator'],
        status: 'active',
        load: '82% load'
      },
      {
        name: 'Channel Allocator',
        department: 'Marketing',
        role: 'Media Mix Allocator',
        description: 'Selects optimal delivery channel per cohort with strategic attribution reasoning.',
        skills: ['channel_allocation', 'attribution_model', 'bid_optimizer'],
        status: 'active',
        load: '60% load'
      }
    ]
  },
  Operations: {
    name: 'Operations',
    color: '#38EF7D',
    tagline: 'Autonomous Infrastructure & Workflow Orchestration',
    description: 'Schedules agent compute cycles, balances task queues, and enforces governance policies across swarms.',
    workers: [
      {
        name: 'Compute Balancer',
        department: 'Operations',
        role: 'Cluster Load Rebalancer',
        description: 'Evaluates cluster task loads and dynamically shifts compute quota across processing queues.',
        skills: ['priority_queue', 'token_budgeter', 'failover_router'],
        status: 'active',
        load: '92% load'
      },
      {
        name: 'Cache Coordinator',
        department: 'Operations',
        role: 'Embedding Cache Eviction Manager',
        description: 'Determines LRU and embedding cache eviction targets to optimize memory utilization.',
        skills: ['lru_eviction', 'cache_optimizer', 'memory_compactor'],
        status: 'active',
        load: '58% load'
      },
      {
        name: 'Latency Sentinel',
        department: 'Operations',
        role: 'SLA Breach Sentinel',
        description: 'Evaluates endpoint response percentiles and flags SLA degradations in real time.',
        skills: ['sla_monitor', 'latency_sentinel', 'alert_dispatcher'],
        status: 'active',
        load: '71% load'
      }
    ]
  },
  Intelligence: {
    name: 'Intelligence',
    color: '#B088FF',
    tagline: 'Global Knowledge Graph & Competitive Synthesis',
    description: 'Maintains competitive intelligence, competitor diffing, and strategic executive briefs.',
    workers: [
      {
        name: 'Signal Harvester',
        department: 'Intelligence',
        role: 'Market Signal Scanner',
        description: 'Monitors buying signals, competitor feature releases, and pricing changes across the web.',
        skills: ['signal_crawler', 'impact_scorer', 'market_radar'],
        status: 'active',
        load: '84% load'
      },
      {
        name: 'Competitor Watcher',
        department: 'Intelligence',
        role: 'Competitive Diff Engine',
        description: 'Diffs prior vs current competitor operational states and flags strategic shifts.',
        skills: ['diff_engine', 'threat_evaluator', 'change_detector'],
        status: 'active',
        load: '77% load'
      },
      {
        name: 'Synthesis Node',
        department: 'Intelligence',
        role: 'Executive Brief Compiler',
        description: 'Combines market signals and competitor diffs into actionable strategic briefs.',
        skills: ['synthesis_engine', 'strategic_advisor', 'brief_compiler'],
        status: 'active',
        load: '68% load'
      }
    ]
  },
  Customer: {
    name: 'Customer',
    color: '#00F0FF',
    tagline: 'Proactive Success & Retention Orchestration',
    description: 'Detects customer friction, scores support sentiments, and drafts retention interventions.',
    workers: [
      {
        name: 'Sentiment Radar',
        department: 'Customer',
        role: 'Support Sentiment Classifier',
        description: 'Scores customer interaction sentiment, urgency levels, and core dissatisfaction drivers.',
        skills: ['sentiment_nlp', 'urgency_classifier', 'friction_detector'],
        status: 'active',
        load: '76% load'
      },
      {
        name: 'Retention Agent',
        department: 'Customer',
        role: 'Autonomous Retention Drafter',
        description: 'Drafts proactive compensation and bandwidth allocation offers for at-risk accounts.',
        skills: ['churn_mitigator', 'retention_drafter', 'credit_allocator'],
        status: 'active',
        load: '64% load'
      },
      {
        name: 'Resolution Synthesizer',
        department: 'Customer',
        role: 'Ticket Resolution Compiler',
        description: 'Synthesizes root cause diagnoses and cohesive issue resolution summaries.',
        skills: ['summary_compiler', 'workflow_patcher', 'ticket_resolver'],
        status: 'active',
        load: '59% load'
      }
    ]
  },
  'Back Office': {
    name: 'Back Office',
    color: '#FF6584',
    tagline: 'Legal, Compliance & Financial Audit',
    description: 'Reconciles invoices, audits ledger balances, and enforces statutory expenditure policies.',
    workers: [
      {
        name: 'Invoice Reconciler',
        department: 'Back Office',
        role: 'Accounts Payable Matcher',
        description: 'Matches vendor invoices against general ledger entries and flags variance discrepancies.',
        skills: ['invoice_matcher', 'ledger_reconciler', 'discrepancy_flagger'],
        status: 'active',
        load: '69% load'
      },
      {
        name: 'Ledger Validator',
        department: 'Back Office',
        role: 'Debit/Credit Balance Verifier',
        description: 'Validates general ledger arithmetic checksums and debit/credit equalization.',
        skills: ['balance_verifier', 'checksum_auditor', 'double_entry'],
        status: 'active',
        load: '61% load'
      },
      {
        name: 'Compliance Auditor',
        department: 'Back Office',
        role: 'Policy Threshold Watchdog',
        description: 'Audits transaction authorizations against corporate policy limits and escalates violations.',
        skills: ['policy_enforcer', 'audit_trail_signer', 'threshold_checker'],
        status: 'active',
        load: '72% load'
      }
    ]
  },
  Deals: {
    name: 'Deals',
    color: '#FFD166',
    tagline: 'Enterprise Deal Structuring & Negotiation',
    description: 'Parses term sheets, models SaaS ARR valuations, and synthesizes balanced negotiation concessions.',
    workers: [
      {
        name: 'Term Sheet Analyzer',
        department: 'Deals',
        role: 'MSA & Covenant Reviewer',
        description: 'Parses enterprise contracts for commitment length, SLA tiering, and exclusivity clauses.',
        skills: ['clause_extractor', 'sla_tier_evaluator', 'legal_diff'],
        status: 'active',
        load: '81% load'
      },
      {
        name: 'Valuation Modeler',
        department: 'Deals',
        role: 'SaaS Valuation Estimator',
        description: 'Calculates ARR valuation multiples and customer lifecycle value bounds.',
        skills: ['multiple_estimator', 'valuation_bounds', 'arr_modeler'],
        status: 'active',
        load: '73% load'
      },
      {
        name: 'Concession Arbiter',
        department: 'Deals',
        role: 'Commercial Trade-Off Arbiter',
        description: 'Synthesizes mutually viable middle-ground deal terms between buyer and seller positions.',
        skills: ['concession_arbiter', 'bargaining_synthesizer', 'tradeoff_modeler'],
        status: 'active',
        load: '86% load'
      }
    ]
  }
};

interface SynapseState {
  scrollProgress: number;
  activeNode: string | null;
  bloomedDepartment: string;
  hoveredNode: string | null;
  setScrollProgress: (progress: number) => void;
  setActiveNode: (node: string | null) => void;
  setBloomedDepartment: (dept: string) => void;
  setHoveredNode: (node: string | null) => void;
}

export const useSynapseStore = create<SynapseState>((set) => ({
  scrollProgress: 0,
  activeNode: null,
  bloomedDepartment: 'Sales',
  hoveredNode: null,
  setScrollProgress: (scrollProgress) => set({ scrollProgress }),
  setActiveNode: (activeNode) => {
    if (activeNode && DEPARTMENTS_DATA[activeNode]) {
      set({ activeNode, bloomedDepartment: activeNode });
    } else {
      set({ activeNode });
    }
  },
  setBloomedDepartment: (bloomedDepartment) => set({ bloomedDepartment }),
  setHoveredNode: (hoveredNode) => set({ hoveredNode })
}));
