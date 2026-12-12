export interface SkillNode {
  id: string;
  name: string;
  department: string;
  cluster: string;
  icon: string; // lucide icon identifier
  isQueen?: boolean;
  isNodeZero?: boolean;
  categoryTag: string; // e.g. 'FULLY AUTONOMOUS' | 'NODE ZERO · BEFORE EVERYTHING'
  summary: string;
  skillDownload: string;
  breaksInto: string[];
  wiredInto: string;
  buildsOn: string;
  whatItReplaces: string;
  ladder: {
    humanLed: string;
    humanAssisted: string;
    fullyAutonomous: string;
  };
  theHuman: string;
  buildNotes: string;
  takeTheSkill: {
    name: string;
    description: string;
    skillFile: string;
  };
  status: 'NOT_STARTED' | 'IN_DEVELOPMENT' | 'LIVE';
  // 2D layout relative coordinates (-100 to 100) or angle
  x?: number;
  y?: number;
  depth?: number;
  parent?: string;
}

export interface DepartmentMeta {
  id: string;
  name: string;
  label: string;
  sublabel: string;
  color: string;
  accentBg: string;
  icon: string;
  angleDeg: number; // orbital angle in degrees
  totalJobs: number;
  clusters: {
    name: string;
    jobsCount: number;
  }[];
}

export const DEPARTMENTS_TREE: Record<string, DepartmentMeta> = {
  Operations: {
    id: 'Operations',
    name: 'OPERATIONS',
    label: 'Operations',
    sublabel: 'onboarding · builds · client ops',
    color: '#38EF7D',
    accentBg: 'rgba(56, 239, 125, 0.15)',
    icon: 'Cpu',
    angleDeg: 90,
    totalJobs: 18,
    clusters: [
      { name: 'CLIENT ONBOARDING', jobsCount: 4 },
      { name: 'INFRASTRUCTURE BUILDS', jobsCount: 5 },
      { name: 'INCIDENT RESPONSE', jobsCount: 5 },
      { name: 'SLA GOVERNANCE', jobsCount: 4 },
    ],
  },
  Intelligence: {
    id: 'Intelligence',
    name: 'INTELLIGENCE',
    label: 'Intelligence',
    sublabel: 'companies · people · markets',
    color: '#00F0FF',
    accentBg: 'rgba(0, 240, 255, 0.15)',
    icon: 'Search',
    angleDeg: 38,
    totalJobs: 21,
    clusters: [
      { name: 'MARKET SURVEILLANCE', jobsCount: 5 },
      { name: 'COMPETITOR RADAR', jobsCount: 5 },
      { name: 'EXECUTIVE TRACKING', jobsCount: 6 },
      { name: 'VALUATION FORECASTING', jobsCount: 5 },
    ],
  },
  Customer: {
    id: 'Customer',
    name: 'CUSTOMER',
    label: 'Customer',
    sublabel: 'support · success · community',
    color: '#FF6584',
    accentBg: 'rgba(255, 101, 132, 0.15)',
    icon: 'HeartHandshake',
    angleDeg: 345,
    totalJobs: 19,
    clusters: [
      { name: 'SUPPORT TRIAGE', jobsCount: 5 },
      { name: 'CHURN PREDICTION', jobsCount: 4 },
      { name: 'ONBOARDING HEALTH', jobsCount: 5 },
      { name: 'COMMUNITY PULSE', jobsCount: 5 },
    ],
  },
  'Back Office': {
    id: 'Back Office',
    name: 'BACK OFFICE',
    label: 'Back Office',
    sublabel: 'finance · legal · people',
    color: '#FFD166',
    accentBg: 'rgba(255, 209, 102, 0.15)',
    icon: 'Coins',
    angleDeg: 295,
    totalJobs: 18,
    clusters: [
      { name: 'AP & EXPENSE AUDIT', jobsCount: 5 },
      { name: 'CONTRACT REDLINING', jobsCount: 4 },
      { name: 'PAYROLL RECONCILIATION', jobsCount: 5 },
      { name: 'COMPLIANCE AUDITING', jobsCount: 4 },
    ],
  },
  Sales: {
    id: 'Sales',
    name: 'SALES',
    label: 'Sales',
    sublabel: 'targeting · outreach · sequencing',
    color: '#7C93FF',
    accentBg: 'rgba(124, 147, 255, 0.15)',
    icon: 'TrendingUp',
    angleDeg: 245,
    totalJobs: 24,
    clusters: [
      { name: 'LEAD SOURCING', jobsCount: 4 },
      { name: 'ENRICHMENT', jobsCount: 4 },
      { name: 'OUTREACH', jobsCount: 5 },
      { name: 'ACCOUNT STRATEGY', jobsCount: 4 },
      { name: 'INBOUND ROUTING', jobsCount: 7 },
    ],
  },
  Deals: {
    id: 'Deals',
    name: 'DEALS',
    label: 'Deals',
    sublabel: 'replies · calls · closing · pipeline',
    color: '#F2A65A',
    accentBg: 'rgba(242, 166, 90, 0.15)',
    icon: 'Briefcase',
    angleDeg: 195,
    totalJobs: 19,
    clusters: [
      { name: 'MEETING INTELLIGENCE', jobsCount: 5 },
      { name: 'OBJECTION HANDLING', jobsCount: 4 },
      { name: 'PROPOSAL GENERATION', jobsCount: 5 },
      { name: 'PIPELINE HYGIENE', jobsCount: 5 },
    ],
  },
  Marketing: {
    id: 'Marketing',
    name: 'MARKETING',
    label: 'Marketing',
    sublabel: 'content · brand · distribution',
    color: '#B088FF',
    accentBg: 'rgba(176, 136, 255, 0.15)',
    icon: 'Sparkles',
    angleDeg: 142,
    totalJobs: 18,
    clusters: [
      { name: 'CONTENT CREATION', jobsCount: 5 },
      { name: 'DISTRIBUTION ENGINE', jobsCount: 4 },
      { name: 'SEO & ORGANIC RADAR', jobsCount: 5 },
      { name: 'PAID ACQUISITION', jobsCount: 4 },
    ],
  },
};

export const NODE_ZERO: SkillNode = {
  id: 'node-zero',
  name: 'Company Knowledge Base',
  department: 'Central Nucleus',
  cluster: 'Second Brain',
  icon: 'Database',
  isNodeZero: true,
  categoryTag: 'NODE ZERO · BEFORE EVERYTHING',
  summary: 'The single place every agent reads from and writes to. Plain files with a strict convention: who the company is, what it sells, how it speaks, what is true right now.',
  skillDownload: '2 runnable skill files · yours to download',
  breaksInto: ['company.md', 'offer.md', 'voice.md', 'clients/', 'meetings/', 'playbooks/', 'STATE.md'],
  wiredInto: 'Shared Memory · Vector Store · SQLite',
  buildsOn: 'Root Infrastructure',
  whatItReplaces: 'Re-briefing every tool, agency, hire, and AI session from scratch, forever. The context tax is invisible because everyone pays it · until one company stops paying it and starts compounding instead.',
  ladder: {
    humanLed: "Context lives in the founder's head and a thousand chat threads. Every new session starts from scratch.",
    humanAssisted: 'Core files exist: company, offer, voice, per-client state · humans update them after meaningful work.',
    fullyAutonomous: 'Every transcript, email, and deliverable writes itself back. Any agent or human reads one page and is current. The brain maintains the brain.',
  },
  theHuman: 'Everyone writes to it, one human owns it · usually the founder, eventually an ops lead. Ownership of the context is the last job that never automates.',
  buildNotes: "Build this before anything else on the map · every department's first node assumes it exists. It is one session of work: scaffold files, get interviewed, install read-before-write rules.",
  takeTheSkill: {
    name: 'Node Zero · knowledge base builder',
    description: 'Scaffolds clean markdown context system for your AI agents to read and write with zero friction.',
    skillFile: 'node_zero_builder.skill.md',
  },
  status: 'LIVE',
  x: 0,
  y: 0,
};

export const SKILL_NODES: Record<string, SkillNode> = {
  'sales-account-enrichment': {
    id: 'sales-account-enrichment',
    name: 'Account Enrichment',
    department: 'Sales',
    cluster: 'ENRICHMENT (4 JOBS)',
    icon: 'Building2',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Layer firmographics, tech stack, and headcount trends onto target accounts.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['firmographic-appender', 'tech-stack-detector', 'growth-signal-scorer'],
    wiredInto: 'Exa · Firecrawl · Clearbit',
    buildsOn: 'Database Mining',
    whatItReplaces: "The research step everyone skips: outreach to a company you don't understand reads like spam because it is.",
    ladder: {
      humanLed: 'A glance at the website before the call.',
      humanAssisted: 'Tech stack, headcount trends, and growth signals appended to every target account on demand.',
      fullyAutonomous: 'Accounts re-enrich on a schedule; material changes (funding, hiring spikes, stack changes) trigger alerts to the targeting layer.',
    },
    theHuman: 'AI owns the work. A human audits outputs on a cadence and owns the strategy it executes · directing, not doing.',
    buildNotes: 'Pairs with Company Deep-Dive in the Intelligence department · enrichment is the bulk pass, deep-dive is surgical one for accounts worth a real pursuit.',
    takeTheSkill: {
      name: 'Data Enrichment Specialist',
      description: 'The Data Enrichment Specialist takes a raw lead list and returns campaign-ready records in one pass: decision-makers, contacts found and appended (emails, phones)...',
      skillFile: 'account_enrichment.skill.md',
    },
    status: 'LIVE',
  },

  'sales-cold-email-drafting': {
    id: 'sales-cold-email-drafting',
    name: 'Cold Email Drafting',
    department: 'Sales',
    cluster: 'OUTREACH (5 JOBS)',
    icon: 'Mail',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Write multi-step cold email sequences tuned to the vertical and offer.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['sequence-writer', 'subject-line-generator', 'spintax-builder'],
    wiredInto: 'Smartlead · Instantly · Lemlist',
    buildsOn: 'ICP Definition · Personalization Research',
    whatItReplaces: "A $60–80k/year SDR's core output · or a $2–4k/month agency retainer that sends the same template to everyone.",
    ladder: {
      humanLed: 'One template, first-name token, pray.',
      humanAssisted: 'The agent writes the full sequence per segment from your offer doc and dossiers; a human approves before launch.',
      fullyAutonomous: "Sequences generate per campaign; A/B variants included, with reply data feeding the next round's angles.",
    },
    theHuman: 'A human approves every new sequence before launch and owns the offer it sells. Once approved, AI varies it within the approved frame.',
    buildNotes: 'Voice is the whole game. The skill reads your offer and tone files before it writes a word · set those up first or you will get competent generic.',
    takeTheSkill: {
      name: 'Cold Email Copywriter',
      description: 'The Cold Email Copywriter writes personalized cold email sequences that get replies without burning company domain reputation.',
      skillFile: 'cold_email_copywriter.skill.md',
    },
    status: 'LIVE',
  },

  'sales-web-maps-scraping': {
    id: 'sales-web-maps-scraping',
    name: 'Web & Maps Scraping',
    department: 'Sales',
    cluster: 'LEAD SOURCING (4 JOBS)',
    icon: 'Filter',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Autonomous extraction of high-intent accounts across Google Maps, LinkedIn, and vertical directories.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['geo-polygon-scanner', 'places-api-extractor', 'deduplication-filter'],
    wiredInto: 'Google Places API · Apify · Playwright',
    buildsOn: 'ICP Definition',
    whatItReplaces: 'Hours of manual manual copy-pasting from local directories and Google searches into CSV spreadsheets.',
    ladder: {
      humanLed: 'Manual searching on Google Maps and copying phone numbers.',
      humanAssisted: 'Script runs for a target zip code; human cleans up duplicate addresses.',
      fullyAutonomous: 'Continuous scanning of entire metropolitan areas with automated deduplication and geo-clustering.',
    },
    theHuman: 'Reviews target geography radius and sets vertical exclusion filters.',
    buildNotes: 'Rate-limiting and rotation proxies are built-in to prevent IP throttling.',
    takeTheSkill: {
      name: 'Geo Web Scraper',
      description: 'Extracts 500+ validated local business leads per run with verified URLs and phone numbers.',
      skillFile: 'web_maps_scraper.skill.md',
    },
    status: 'LIVE',
  },

  'sales-database-mining': {
    id: 'sales-database-mining',
    name: 'Database Mining',
    department: 'Sales',
    cluster: 'LEAD SOURCING (4 JOBS)',
    icon: 'Database',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Filters and queries raw contact databases (Apollo, Crunchbase, ZoomInfo) for active ICP criteria.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['query-compiler', 'icp-filter-evaluator', 'export-normalizer'],
    wiredInto: 'Apollo API · Crunchbase · Clay',
    buildsOn: 'Company Knowledge Base',
    whatItReplaces: 'Junior sales reps spending entire mornings applying filters in Apollo.',
    ladder: {
      humanLed: 'Manually tweaking 15 dropdown filters in Apollo.',
      humanAssisted: 'Prompt-driven search builder generating list previews.',
      fullyAutonomous: 'Automatic daily replenishment of ICP accounts matching buying triggers.',
    },
    theHuman: 'Approves buyer persona definitions and headcount thresholds.',
    buildNotes: 'Caches query results to avoid paying redundant API credits.',
    takeTheSkill: {
      name: 'B2B Database Miner',
      description: 'Auto-queries multi-database aggregators and extracts clean contact dossiers.',
      skillFile: 'database_miner.skill.md',
    },
    status: 'LIVE',
  },

  'sales-email-verification': {
    id: 'sales-email-verification',
    name: 'Email Verification',
    department: 'Sales',
    cluster: 'ENRICHMENT (4 JOBS)',
    icon: 'CheckCircle2',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Triple-layer MX, SMTP handshake, and catch-all verification to guarantee sub-1% bounce rates.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['mx-dns-checker', 'smtp-handshake-prober', 'catchall-evaluator'],
    wiredInto: 'NeverBounce · MillionVerifier · ZeroBounce',
    buildsOn: 'Database Mining',
    whatItReplaces: 'Domain reputation burn and spam-box landing caused by unverified scraped emails.',
    ladder: {
      humanLed: 'Sending emails blind and watching deliverability tank.',
      humanAssisted: 'Manual CSV uploads to online verification portals.',
      fullyAutonomous: 'Inline SMTP probing with auto-quarantine for risky domains.',
    },
    theHuman: 'Monitors overall inbox health scores and SPF/DKIM flags.',
    buildNotes: 'Strict quarantine: any inbox flagged as risky is discarded before entering outreach pipelines.',
    takeTheSkill: {
      name: 'Inbox Deliverability Guard',
      description: 'Zero-bounce validation suite ensuring 99.4%+ inbox landing rates.',
      skillFile: 'email_verifier.skill.md',
    },
    status: 'LIVE',
  },

  'sales-fit-scoring': {
    id: 'sales-fit-scoring',
    name: 'Fit Scoring',
    department: 'Sales',
    cluster: 'ENRICHMENT (4 JOBS)',
    icon: 'BarChart3',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Machine learning ICP fit scoring ranking accounts from 0–100 based on tech stack and intent.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['feature-encoder', 'scoring-model-evaluator', 'tier-assigner'],
    wiredInto: 'Proprietary ML Model · Python Scikit',
    buildsOn: 'Account Enrichment',
    whatItReplaces: 'Reps pitching unqualified leads who will never buy.',
    ladder: {
      humanLed: 'Gut-feel assessment of lead quality.',
      humanAssisted: 'Checklist rubrics scored manually in CRM.',
      fullyAutonomous: 'Algorithmic 0–100 fit score ranking every inbound and outbound target.',
    },
    theHuman: 'Calibrates weights on key tech-stack signals.',
    buildNotes: 'Directly influences Nash Bargaining allocation priority for the Sales Queen.',
    takeTheSkill: {
      name: 'ICP Fit Ranker',
      description: 'Scores leads with calibrated Bayesian likelihood of closing.',
      skillFile: 'fit_scorer.skill.md',
    },
    status: 'LIVE',
  },

  'sales-social-mining': {
    id: 'sales-social-mining',
    name: 'Social Mining',
    department: 'Sales',
    cluster: 'LEAD SOURCING (4 JOBS)',
    icon: 'Users',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Monitors executive LinkedIn posts, hiring announcements, and Twitter activity for buying triggers.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['post-sentiment-analyzer', 'hiring-spike-detector', 'intent-classifier'],
    wiredInto: 'PhantomBuster · LinkedIn API',
    buildsOn: 'Web & Maps Scraping',
    whatItReplaces: 'SDRs endlessly scrolling LinkedIn feeds hoping to stumble on a relevant post.',
    ladder: {
      humanLed: 'Manual scrolling of target account feeds.',
      humanAssisted: 'Keyword alerts sending email notifications.',
      fullyAutonomous: 'Automated signal synthesis feeding personalized cold outreach hooks.',
    },
    theHuman: 'Sets tone thresholds for engagement.',
    buildNotes: 'Parses tone to prevent embarrassing automated outreach on sensitive company news.',
    takeTheSkill: {
      name: 'Executive Signal Harvester',
      description: 'Extracts timely triggers from executive posts and hiring changes.',
      skillFile: 'social_miner.skill.md',
    },
    status: 'IN_DEVELOPMENT',
  },

  'sales-list-building': {
    id: 'sales-list-building',
    name: 'List Building',
    department: 'Sales',
    cluster: 'LEAD SOURCING (4 JOBS)',
    icon: 'Menu',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Compiles, de-duplicates, and normalizes disparate scraped leads into unified CRM-ready lists.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['dedup-engine', 'fuzzy-matcher', 'schema-normalizer'],
    wiredInto: 'HubSpot · Salesforce API',
    buildsOn: 'Database Mining · Social Mining',
    whatItReplaces: 'Messy spreadsheets with mismatched column names and duplicate entries.',
    ladder: {
      humanLed: 'Manual VLOOKUP in Excel.',
      humanAssisted: 'Zapier deduplication rules.',
      fullyAutonomous: 'Automated schema mapping and entity resolution across all lead sources.',
    },
    theHuman: 'Defines CRM property schemas and lifecycle stages.',
    buildNotes: 'Maintains canonical account IDs across all department agents.',
    takeTheSkill: {
      name: 'Master List Builder',
      description: 'Unified CRM pipeline organizer with fuzzy duplicate elimination.',
      skillFile: 'list_builder.skill.md',
    },
    status: 'LIVE',
  },

  'intel-market-radar': {
    id: 'intel-market-radar',
    name: 'Competitor Radar',
    department: 'Intelligence',
    cluster: 'COMPETITOR RADAR',
    icon: 'Radar',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Tracks competitor pricing changes, product releases, patent filings, and messaging pivots in real time.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['pricing-diff-crawler', 'changelog-monitor', 'press-release-evaluator'],
    wiredInto: 'Exa · Firecrawl · SEC EDGAR',
    buildsOn: 'Company Knowledge Base',
    whatItReplaces: 'Quarterly competitive battlecards that are out of date the day they are published.',
    ladder: {
      humanLed: 'Checking competitor websites once every six months.',
      humanAssisted: 'Google Alerts sending dozens of uncurated emails.',
      fullyAutonomous: 'Daily automated competitive delta briefs pushed to Slack and Second Brain.',
    },
    theHuman: 'Reviews high-impact strategic pivots.',
    buildNotes: 'Generates objection-handling snippets directly consumed by the Deals Queen.',
    takeTheSkill: {
      name: 'Competitive Radar Bot',
      description: 'Continuous competitor intelligence gathering and battlecard updater.',
      skillFile: 'competitor_radar.skill.md',
    },
    status: 'LIVE',
  },

  'deals-meeting-intelligence': {
    id: 'deals-meeting-intelligence',
    name: 'Meeting Intelligence',
    department: 'Deals',
    cluster: 'MEETING INTELLIGENCE',
    icon: 'Headphones',
    categoryTag: 'FULLY AUTONOMOUS',
    summary: 'Analyzes call transcripts, extracts buyer objections, and logs next steps directly into CRM.',
    skillDownload: '1 runnable skill file · yours to download',
    breaksInto: ['transcript-parser', 'objection-extractor', 'action-item-assigner'],
    wiredInto: 'Gong API · Fathom · Fireflies',
    buildsOn: 'Company Knowledge Base',
    whatItReplaces: 'Reps forgetting to take notes and pipeline deals slipping through the cracks.',
    ladder: {
      humanLed: 'Scribbling notes on notepads during calls.',
      humanAssisted: 'AI transcript summaries skimmed by the rep.',
      fullyAutonomous: 'Complete structured CRM sync, follow-up draft created within 2 minutes of call ending.',
    },
    theHuman: 'Conducts the live closing conversation.',
    buildNotes: 'Integrates with Second Brain to update global customer objections in real time.',
    takeTheSkill: {
      name: 'Deal Intelligence Scribe',
      description: 'Extracts deal velocity blockers and drafts instant follow-up emails.',
      skillFile: 'meeting_intelligence.skill.md',
    },
    status: 'LIVE',
  },
};

// Sub-agent constellation nodes generated per department to reach 137 agents
export function generateFullConstellationNodes(): SkillNode[] {
  const nodes: SkillNode[] = [NODE_ZERO];

  // Add rich hand-crafted nodes
  Object.values(SKILL_NODES).forEach((n) => nodes.push(n));

  // Auto-generate realistic satellite worker nodes across all 7 departments
  Object.entries(DEPARTMENTS_TREE).forEach(([deptKey, deptMeta]) => {
    deptMeta.clusters.forEach((cluster, cIdx) => {
      for (let j = 0; j < cluster.jobsCount; j++) {
        const id = `${deptKey.toLowerCase().replace(/\s+/g, '-')}-${cluster.name.toLowerCase().replace(/\s+/g, '-')}-worker-${j + 1}`;
        // Skip if already in SKILL_NODES
        if (!nodes.find((n) => n.id === id)) {
          const names = [
            'Signal Appender', 'Schema Validator', 'Outbound Sequencer', 'Webhook Trigger',
            'Context Distiller', 'Compliance Guard', 'Token Budgeter', 'Latency Prober',
            'Anomaly Detector', 'State Reconciler', 'Digest Generator', 'Metric Aggregator'
          ];
          const name = `${cluster.name.split(' ')[0]} ${names[(cIdx * 3 + j) % names.length]}`;

          nodes.push({
            id,
            name,
            department: deptKey,
            cluster: cluster.name,
            icon: 'Layers',
            categoryTag: 'FULLY AUTONOMOUS',
            summary: `Autonomous worker executing specialized sub-task in ${cluster.name.toLowerCase()}.`,
            skillDownload: '1 runnable skill file · yours to download',
            breaksInto: [`${id}-worker`, 'telemetry-reporter'],
            wiredInto: 'SynapseOS Second Brain · FastAPI',
            buildsOn: 'Node Zero',
            whatItReplaces: 'Repetitive manual workflow coordination between departments.',
            ladder: {
              humanLed: 'Manual step executed in browser tabs.',
              humanAssisted: 'Human triggers button in dashboard.',
              fullyAutonomous: 'Executed autonomously under Nash Bargaining CPU cycle constraints.',
            },
            theHuman: 'Monitors overall department health and sets Nash priority weights.',
            buildNotes: `Operates under ${deptKey} Queen delegation.`,
            takeTheSkill: {
              name: `${name} Specialist`,
              description: `Autonomous agent package for ${name}.`,
              skillFile: `${id}.skill.md`,
            },
            status: j % 3 === 0 ? 'LIVE' : j % 3 === 1 ? 'IN_DEVELOPMENT' : 'NOT_STARTED',
          });
        }
      }
    });
  });

  return nodes;
}
