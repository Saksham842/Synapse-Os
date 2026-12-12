'use client';

import React, { useState, useRef, useEffect, useMemo, useCallback } from 'react';
import { NODE_ZERO, SkillNode } from '@/data/workforceSkillTreeData';
import SkillTreeDrawer from './SkillTreeDrawer';

/* =========================================================================
   SVG ICONS DICTIONARY (Exact SVG paths from SkillTree / Altari app-map)
   ========================================================================= */
const ICONS: Record<string, string> = {
  'trend-up': '<path d="M3 17l6-6 4 4 7-7"/><path d="M14 8h6v6"/>',
  briefcase: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>',
  play: '<path d="M8 5l12 7-12 7V5z"/>',
  box: '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>',
  search: '<circle cx="10" cy="10" r="6"/><path d="M15 15l6 6"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-7 8-7s8 3 8 7"/>',
  dollar: '<path d="M12 3v18"/><path d="M17 7c-1-1.5-2.5-2-5-2-3 0-4.5 1.5-4.5 3.5S9 12 12 12s4.5 1.5 4.5 3.5S15 19 12 19c-2.5 0-4-.5-5-2"/>',
  sparkle: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2 2-6z"/>',
  file: '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>',
  check: '<polyline points="20 6 9 17 4 12"/>',
  'check-circle': '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
  globe: '<circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
  target: '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
  mail: '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22 6 12 13 2 6"/>',
  database: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/>',
  cpu: '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
  zap: '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
  layers: '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>',
  terminal: '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>',
  bookmark: '<path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
  compass: '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
  funnel: '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>',
  list: '<line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/>',
  users: '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  building: '<rect x="4" y="2" width="16" height="20" rx="2"/><line x1="9" y1="22" x2="9" y2="22.01"/><line x1="15" y1="22" x2="15" y2="22.01"/><line x1="9" y1="6" x2="9" y2="6.01"/><line x1="15" y1="6" x2="15" y2="6.01"/><line x1="9" y1="10" x2="9" y2="10.01"/><line x1="15" y1="10" x2="15" y2="10.01"/><line x1="9" y1="14" x2="9" y2="14.01"/><line x1="15" y1="14" x2="15" y2="14.01"/>',
  'chart-bar': '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
};

const DOM_ICONS: Record<string, string> = {
  Sales: 'trend-up',
  Deals: 'briefcase',
  Marketing: 'play',
  Operations: 'box',
  Intelligence: 'search',
  Customer: 'user',
  'Back Office': 'dollar',
};

const JOB_ICON_KEYS = ['file', 'check', 'search', 'target', 'mail', 'database', 'cpu', 'zap', 'layers', 'globe', 'bookmark', 'compass'];
function getJobIcon(name: string, index: number): string {
  const n = name.toLowerCase();
  if (n.includes('web & maps') || n.includes('scraping') || n.includes('filter') || n.includes('funnel')) return 'funnel';
  if (n.includes('list') || n.includes('building') || n.includes('queue')) return 'list';
  if (n.includes('social') || n.includes('community') || n.includes('people') || n.includes('person') || n.includes('user')) return 'users';
  if (n.includes('data') || n.includes('mining') || n.includes('enrich') || n.includes('db')) return 'database';
  if (n.includes('email') || n.includes('mail') || n.includes('outreach') || n.includes('send') || n.includes('message')) return 'mail';
  if (n.includes('company') || n.includes('account') || n.includes('firm') || n.includes('office') || n.includes('entity')) return 'building';
  if (n.includes('verify') || n.includes('check') || n.includes('qa') || n.includes('compliance')) return 'check-circle';
  if (n.includes('score') || n.includes('scoring') || n.includes('metric') || n.includes('report') || n.includes('pacing')) return 'chart-bar';
  if (n.includes('contact') || n.includes('stack') || n.includes('layer')) return 'layers';
  if (n.includes('target') || n.includes('icp') || n.includes('model')) return 'target';
  if (n.includes('search') || n.includes('detect') || n.includes('research') || n.includes('audit')) return 'search';
  if (n.includes('doc') || n.includes('pack') || n.includes('file') || n.includes('sop')) return 'file';
  if (n.includes('portal') || n.includes('maps') || n.includes('sync')) return 'globe';
  if (n.includes('tech') || n.includes('integration') || n.includes('build') || n.includes('code')) return 'cpu';
  if (n.includes('deal') || n.includes('close') || n.includes('trigger') || n.includes('revenue')) return 'zap';
  return JOB_ICON_KEYS[index % JOB_ICON_KEYS.length];
}

/* =========================================================================
   AUTHENTIC 7-DEPARTMENT WORKFORCE TREE DATA
   ========================================================================= */
interface RawJob {
  name: string;
  desc: string;
  skills: string[];
  tools?: string[];
  level?: 'autonomous' | 'assisted' | 'manual';
}

interface RawFunction {
  name: string;
  jobs: RawJob[];
}

interface RawDepartment {
  name: string;
  sub: string;
  color: string;
  functions: RawFunction[];
}

const TREE_DATA: RawDepartment[] = [
  {
    name: 'Sales',
    sub: 'targeting · outreach · sequencing',
    color: '#FF9D5C',
    functions: [
      {
        name: 'Targeting',
        jobs: [
          { name: 'ICP Definition', desc: 'Define ideal customer profiles per vertical.', skills: ['icp-profiler'], level: 'autonomous' },
          { name: 'Market Mapping', desc: 'Map addressable accounts in target sector.', skills: ['tam-mapper'], level: 'autonomous' },
          { name: 'Trigger Detection', desc: 'Watch buying triggers: hiring, funding, tech.', skills: ['signal-watcher'], level: 'assisted' },
          { name: 'Lookalike Modeling', desc: 'Find accounts shaped like best closed deals.', skills: ['lookalike-builder'], level: 'assisted' },
        ],
      },
      {
        name: 'Lead Sourcing',
        jobs: [
          { name: 'Database Mining', desc: 'Mine verified target companies from databases.', skills: ['query-builder'], level: 'autonomous' },
          { name: 'Web & Maps Scraping', desc: 'Scrape niche and localized databases.', skills: ['maps-scraper'], level: 'autonomous' },
          { name: 'Social Mining', desc: 'Harvest commenters, followers, and engagers.', skills: ['comment-miner'], level: 'autonomous' },
          { name: 'List Building', desc: 'Merge, dedupe, and normalize lead lists.', skills: ['list-deduper'], level: 'autonomous' },
        ],
      },
      {
        name: 'Enrichment',
        jobs: [
          { name: 'Contact Enrichment', desc: 'Find verified emails, phones, and LinkedIn.', skills: ['email-finder'], level: 'autonomous' },
          { name: 'Email Verification', desc: 'SMTP handshake and bounce prevention.', skills: ['smtp-verifier'], level: 'autonomous' },
          { name: 'Account Enrichment', desc: 'Layer firmographics, headcount, tech stack.', skills: ['stack-detector'], level: 'autonomous' },
          { name: 'Fit Scoring', desc: 'Score leads against qualification model.', skills: ['fit-scorer'], level: 'autonomous' },
        ],
      },
      {
        name: 'Outreach Writing',
        jobs: [
          { name: 'Personalization Research', desc: 'Extract hooks, common ground, and triggers.', skills: ['dossier-builder'], level: 'autonomous' },
          { name: 'Cold Email Drafting', desc: 'Write multi-step bespoke email sequences.', skills: ['sequence-writer'], level: 'autonomous' },
          { name: 'LinkedIn Messaging', desc: 'Natural connection notes and follow-ups.', skills: ['dm-sequencer'], level: 'autonomous' },
          { name: 'Proof Matching', desc: 'Select case study tailored to prospect pain.', skills: ['case-matcher'], level: 'autonomous' },
          { name: 'Cold-Call Scripting', desc: 'Dynamic branching cold call scripts.', skills: ['call-scripter'], level: 'autonomous' },
          { name: 'Video Prospecting', desc: 'Personalized video scripts under 90s.', skills: ['video-scripter'], level: 'autonomous' },
        ],
      },
      {
        name: 'Sequencing & Send',
        jobs: [
          { name: 'Campaign Orchestration', desc: 'Multi-touch omnichannel timing cadences.', skills: ['cadence-builder'], level: 'autonomous' },
          { name: 'Campaign Launch', desc: 'Push ready sequences into senders.', skills: ['campaign-pusher'], level: 'autonomous' },
          { name: 'Deliverability', desc: 'Warmup monitoring, spam score audit.', skills: ['warmup-monitor'], level: 'assisted' },
          { name: 'Send Optimization', desc: 'Timezone pacing to maximize open rates.', skills: ['pacing-scheduler'], level: 'autonomous' },
        ],
      },
    ],
  },
  {
    name: 'Deals',
    sub: 'replies · calls · closing · pipeline',
    color: '#EF4444',
    functions: [
      {
        name: 'Reply Handling',
        jobs: [
          { name: 'Reply Classification', desc: 'Tag replies: positive, objection, ooo, no.', skills: ['intent-tagger'], level: 'autonomous' },
          { name: 'Objection Response', desc: 'Draft rebuttals from proven objection playbook.', skills: ['objection-drafter'], level: 'assisted' },
          { name: 'Hot-Lead Routing', desc: 'Instant alert and CRM stage promotion.', skills: ['lead-promoter'], level: 'autonomous' },
          { name: 'Meeting Booking', desc: 'Interactive slot proposal and cal link push.', skills: ['calendar-booker'], level: 'autonomous' },
          { name: 'Referral Capture', desc: 'Extract colleague names and route warm intro.', skills: ['intro-router'], level: 'autonomous' },
        ],
      },
      {
        name: 'Inbound',
        jobs: [
          { name: 'Speed-to-Lead', desc: 'Acknowledge inquiries within 180 seconds.', skills: ['instant-responder'], level: 'autonomous' },
          { name: 'Lead Qualification', desc: 'Score intake form and detect budget signals.', skills: ['qual-scorer'], level: 'autonomous' },
          { name: 'Comment-CTA Fulfillment', desc: 'Fulfill lead magnets via DM automation.', skills: ['dm-fulfiller'], level: 'autonomous' },
          { name: 'Inbox Triage', desc: 'Route incoming mail: deal vs client vs noise.', skills: ['inbox-triager'], level: 'autonomous' },
        ],
      },
      {
        name: 'Call Cycle',
        jobs: [
          { name: 'Pre-Call Briefing', desc: 'Generate attendee brief 10m before call.', skills: ['prep-brief-builder'], level: 'autonomous' },
          { name: 'Call Capture', desc: 'Record, transcribe, and index meeting audio.', skills: ['audio-transcriber'], level: 'autonomous' },
          { name: 'Post-Call Debrief', desc: 'Extract action items, commitments, decisions.', skills: ['action-extractor'], level: 'autonomous' },
          { name: 'Follow-Up Drafting', desc: 'Draft recap with next steps within 1 hour.', skills: ['recap-writer'], level: 'autonomous' },
          { name: 'Objection Library', desc: 'Mine calls to find objections and win rates.', skills: ['objection-miner'], level: 'assisted' },
        ],
      },
      {
        name: 'Deal Artifacts',
        jobs: [
          { name: 'Demo Prototyping', desc: 'Generate visual interactive demo prototype.', skills: ['prototype-builder'], level: 'autonomous' },
          { name: 'Proposal Generation', desc: 'Produce branded proposal PDF from notes.', skills: ['proposal-writer'], level: 'autonomous' },
          { name: 'Deal Room Assembly', desc: 'Spin up tracked deal microsite per client.', skills: ['deal-room-gen'], level: 'autonomous' },
          { name: 'Agreement Drafting', desc: 'Assemble contracts upon verbal agreement.', skills: ['contract-drafter'], level: 'assisted' },
          { name: 'Pricing Support', desc: 'Model tier anchors, phases, ROI calculator.', skills: ['roi-modeler'], level: 'autonomous' },
        ],
      },
      {
        name: 'Pipeline Ops',
        jobs: [
          { name: 'CRM Hygiene', desc: 'Deduplicate, validate stages, audit fields.', skills: ['crm-auditor'], level: 'autonomous' },
          { name: 'Pipeline Reporting', desc: 'Weekly pipeline status and bottleneck alerts.', skills: ['funnel-analyzer'], level: 'autonomous' },
          { name: 'Forecasting', desc: 'Probability-weighted revenue forecasting.', skills: ['revenue-forecaster'], level: 'assisted' },
          { name: 'Reactivation', desc: 'Revive lost/stalled deals on smart cadence.', skills: ['deal-reviver'], level: 'autonomous' },
          { name: 'Win/Loss Analysis', desc: 'Mine underlying reasons for deal outcomes.', skills: ['pattern-miner'], level: 'manual' },
        ],
      },
    ],
  },
  {
    name: 'Marketing',
    sub: 'content · brand · distribution',
    color: '#A78BFA',
    functions: [
      {
        name: 'Insights',
        jobs: [
          { name: 'Performance Mining', desc: 'Rank content library to identify top angles.', skills: ['corpus-ranker'], level: 'autonomous' },
          { name: 'Trend Monitoring', desc: 'Scan ecosystem for viral topics and formats.', skills: ['trend-watcher'], level: 'autonomous' },
          { name: 'Competitor Analysis', desc: 'Transcribe and extract competitor hooks.', skills: ['hook-miner'], level: 'autonomous' },
          { name: 'Audience Analysis', desc: 'Cluster comment questions into content ideas.', skills: ['question-clusterer'], level: 'autonomous' },
        ],
      },
      {
        name: 'Creation',
        jobs: [
          { name: 'Hook Writing', desc: 'Generate and score viral hooks from formats.', skills: ['hook-generator'], level: 'autonomous' },
          { name: 'Script Writing', desc: 'Draft video/reel scripts matching tone.', skills: ['script-writer'], level: 'autonomous' },
          { name: 'Caption Writing', desc: 'Platform-optimized captions with CTAs.', skills: ['caption-writer'], level: 'autonomous' },
          { name: 'Carousel Production', desc: 'Layout and export high-conversion slides.', skills: ['slide-generator'], level: 'autonomous' },
          { name: 'Video Production', desc: 'Programmatic subtitle overlays and motion.', skills: ['video-compositor'], level: 'autonomous' },
          { name: 'Image Generation', desc: 'Generate branded imagery and covers.', skills: ['image-synth'], level: 'assisted' },
          { name: 'Thumbnail & Cover Design', desc: 'Click-tested graphic thumbnails.', skills: ['thumbnail-builder'], level: 'assisted' },
          { name: 'Ad Creative', desc: 'Iterate paid acquisition angles and copy.', skills: ['ad-builder'], level: 'assisted' },
          { name: 'Landing Page Copy', desc: 'Conversion landing pages with FAQ & proof.', skills: ['page-copywriter'], level: 'autonomous' },
          { name: 'Deck Production', desc: 'Keynote and webinar deck slide creation.', skills: ['deck-builder'], level: 'autonomous' },
        ],
      },
      {
        name: 'Repurposing',
        jobs: [
          { name: 'Cross-Platform Adaptation', desc: 'Transform longform into X, LinkedIn, IG.', skills: ['format-adapter'], level: 'autonomous' },
          { name: 'Clip Extraction', desc: 'Extract bite-sized clips with captions.', skills: ['clip-finder'], level: 'assisted' },
          { name: 'Lead-Magnet Builds', desc: 'Turn articles into downloadable guides.', skills: ['guide-builder'], level: 'autonomous' },
        ],
      },
      {
        name: 'Distribution',
        jobs: [
          { name: 'Publishing', desc: 'Automate scheduled cross-platform posting.', skills: ['post-publisher'], level: 'assisted' },
          { name: 'Newsletter & Broadcast', desc: 'Weekly publication assembly and dispatch.', skills: ['newsletter-builder'], level: 'autonomous' },
          { name: 'SEO & GEO', desc: 'Optimize content for search & LLM indexing.', skills: ['schema-optimizer'], level: 'autonomous' },
          { name: 'OG & Share Surface', desc: 'Dynamic open-graph previews per page.', skills: ['og-image-generator'], level: 'autonomous' },
        ],
      },
      {
        name: 'Brand Deals',
        jobs: [
          { name: 'Deal Scripting', desc: 'Sponsored integration script writing.', skills: ['sponsor-scripter'], level: 'autonomous' },
          { name: 'Approval Docs', desc: 'Generate brand safety sign-off sheets.', skills: ['approval-pack-builder'], level: 'autonomous' },
        ],
      },
    ],
  },
  {
    name: 'Operations',
    sub: 'onboarding · builds · client ops',
    color: '#5EEAD4',
    functions: [
      {
        name: 'Onboarding',
        jobs: [
          { name: 'Kickoff Pack', desc: 'Scaffold project assets on deal closed.', skills: ['kickoff-scaffolder'], level: 'autonomous' },
          { name: 'Access Collection', desc: 'Verify API keys and credentials securely.', skills: ['credential-collector'], level: 'assisted' },
          { name: 'Project Scaffolding', desc: 'Initialize repos, context, sprint boards.', skills: ['repo-scaffolder'], level: 'autonomous' },
        ],
      },
      {
        name: 'Build Ops',
        jobs: [
          { name: 'Document Extraction', desc: 'OCR and structured parsing of PDF archives.', skills: ['doc-parser'], level: 'autonomous' },
          { name: 'Integration Builds', desc: 'Wire webhook endpoints and CRM connectors.', skills: ['webhook-integrator'], level: 'autonomous' },
          { name: 'Data Migration', desc: 'Cleanse and transfer database records.', skills: ['data-migrator'], level: 'assisted' },
          { name: 'Portal Provisioning', desc: 'Spin up branded client dashboards.', skills: ['portal-provisioner'], level: 'autonomous' },
          { name: 'QA & Verification', desc: 'Automated test suites on delivered systems.', skills: ['qa-verifier'], level: 'assisted' },
          { name: 'Agent Evaluation', desc: 'Benchmark agent reasoning against test set.', skills: ['eval-harness'], level: 'assisted' },
        ],
      },
      {
        name: 'Reliability',
        jobs: [
          { name: 'Monitoring & Alerting', desc: 'Realtime heartbeat checks on microservices.', skills: ['uptime-watcher'], level: 'assisted' },
          { name: 'Cost & Usage Tracking', desc: 'Token usage tracking and budget guardrails.', skills: ['token-auditor'], level: 'autonomous' },
          { name: 'Incident Response', desc: 'Auto-triage error logs and draft fixes.', skills: ['incident-triager'], level: 'assisted' },
        ],
      },
      {
        name: 'Client Comms',
        jobs: [
          { name: 'Status Updates', desc: 'Automate weekly Friday deliverables summary.', skills: ['status-reporter'], level: 'autonomous' },
          { name: 'Meeting Follow-Ups', desc: 'Translate client requests into tasks.', skills: ['task-creator'], level: 'autonomous' },
          { name: 'Portal Sync', desc: 'Publish completed milestone artifacts.', skills: ['portal-syncer'], level: 'autonomous' },
        ],
      },
      {
        name: 'Knowledge',
        jobs: [
          { name: 'Transcript Processing', desc: 'Structure meetings into searchable memories.', skills: ['memory-indexer'], level: 'autonomous' },
          { name: 'Context Maintenance', desc: 'Update system knowledge files in git.', skills: ['knowledge-sync'], level: 'autonomous' },
          { name: 'SOP Generation', desc: 'Synthesize standard operating procedures.', skills: ['sop-builder'], level: 'manual' },
          { name: 'Handoff Docs', desc: 'Technical documentation for delivery.', skills: ['handoff-generator'], level: 'assisted' },
        ],
      },
    ],
  },
  {
    name: 'Intelligence',
    sub: 'companies · people · markets',
    color: '#7DD3FC',
    functions: [
      {
        name: 'Companies',
        jobs: [
          { name: 'Company Deep-Dive', desc: 'Org charts, financials, competitive posture.', skills: ['dossier-compiler'], level: 'autonomous' },
          { name: 'Tech-Stack Detection', desc: 'Analyze client tech stack and vulnerabilities.', skills: ['stack-analyzer'], level: 'autonomous' },
          { name: 'Funding & Financials Lookup', desc: 'Track funding rounds, valuation, revenue.', skills: ['funding-tracker'], level: 'autonomous' },
          { name: 'Buying-Committee Mapping', desc: 'Identify decision-makers and influencers.', skills: ['stakeholder-mapper'], level: 'assisted' },
        ],
      },
      {
        name: 'People',
        jobs: [
          { name: 'Person Research', desc: 'Career history, publications, talking points.', skills: ['person-profiler'], level: 'autonomous' },
          { name: 'Network Mapping', desc: 'Map warm introduction paths across nodes.', skills: ['graph-analyzer'], level: 'manual' },
          { name: 'Warm-Path Finding', desc: 'Identify shortest route to target prospect.', skills: ['intro-finder'], level: 'assisted' },
        ],
      },
      {
        name: 'Markets',
        jobs: [
          { name: 'Competitor Teardown', desc: 'Feature matrices, pricing tiers, weaknesses.', skills: ['competitor-matrix'], level: 'autonomous' },
          { name: 'Vertical Analysis', desc: 'TAM, CAGR, and regulatory landscape.', skills: ['vertical-scanner'], level: 'autonomous' },
          { name: 'Pricing Research', desc: 'Market benchmarks and elasticity studies.', skills: ['pricing-scanner'], level: 'autonomous' },
          { name: 'TAM / Market Sizing', desc: 'Calculate total addressable market.', skills: ['tam-sizer'], level: 'autonomous' },
        ],
      },
      {
        name: 'Monitoring',
        jobs: [
          { name: 'Account Monitoring', desc: 'Alert on leadership changes, filings, news.', skills: ['account-watcher'], level: 'assisted' },
          { name: 'News & Mention Tracking', desc: 'Scan RSS, PR wires, social media.', skills: ['mention-tracker'], level: 'assisted' },
          { name: 'Alert Routing', desc: 'Route actionable intelligence directly to Slack.', skills: ['alert-router'], level: 'autonomous' },
        ],
      },
      {
        name: 'Synthesis',
        jobs: [
          { name: 'Research Reports', desc: 'Comprehensive cited whitepapers and briefs.', skills: ['report-generator'], level: 'autonomous' },
          { name: 'Data Visualization', desc: 'Generate charts, graphs, flow diagrams.', skills: ['chart-builder'], level: 'autonomous' },
          { name: 'Adversarial Verification', desc: 'Cross-examine claims and audit facts.', skills: ['fact-verifier'], level: 'autonomous' },
        ],
      },
    ],
  },
  {
    name: 'Customer',
    sub: 'support · success · community',
    color: '#FB7185',
    functions: [
      {
        name: 'Support',
        jobs: [
          { name: 'Ticket Triage', desc: 'Route tickets based on urgency and topic.', skills: ['ticket-router'], level: 'assisted' },
          { name: 'FAQ & Self-Serve', desc: 'Answer questions from verified knowledge base.', skills: ['kb-responder'], level: 'autonomous' },
          { name: 'Escalations', desc: 'Detect churn threats and page lead engineer.', skills: ['escalation-pager'], level: 'assisted' },
          { name: 'Macro Authoring', desc: 'Draft reusable response macros from tickets.', skills: ['macro-creator'], level: 'autonomous' },
        ],
      },
      {
        name: 'Success',
        jobs: [
          { name: 'Onboarding Journeys', desc: 'Milestone tracking and setup guidance.', skills: ['journey-tracker'], level: 'autonomous' },
          { name: 'Health Scoring', desc: 'Monitor telemetry and compute health index.', skills: ['health-scorer'], level: 'assisted' },
          { name: 'Churn Prediction', desc: 'Early warning indicators for low engagement.', skills: ['churn-predictor'], level: 'assisted' },
          { name: 'Renewals & Expansion', desc: 'Flag expansion upsell and contract renew.', skills: ['renewal-flagger'], level: 'manual' },
          { name: 'Advocacy & Referrals', desc: 'Prompt top advocates for reviews and intro.', skills: ['advocacy-asker'], level: 'assisted' },
          { name: 'QBR Prep', desc: 'Synthesize quarterly value reports for clients.', skills: ['qbr-builder'], level: 'autonomous' },
        ],
      },
      {
        name: 'Community',
        jobs: [
          { name: 'Engagement & Replies', desc: 'Respond to forum and Discord discussions.', skills: ['discord-responder'], level: 'autonomous' },
          { name: 'Moderation', desc: 'Filter spam and maintain guidelines.', skills: ['spam-filter'], level: 'assisted' },
          { name: 'Member Spotlights', desc: 'Highlight user wins and build testimonials.', skills: ['win-spotlighter'], level: 'manual' },
          { name: 'Event Coordination', desc: 'Coordinate webinars and community AMAs.', skills: ['event-planner'], level: 'manual' },
        ],
      },
    ],
  },
  {
    name: 'Back Office',
    sub: 'money in · books · office · people',
    color: '#FACC15',
    functions: [
      {
        name: 'Money In',
        jobs: [
          { name: 'Invoice Generation', desc: 'Automate multi-currency billing and tax.', skills: ['invoice-generator'], level: 'autonomous' },
          { name: 'Payment Tracking', desc: 'Reconcile Stripe and bank deposits in real time.', skills: ['deposit-reconciler'], level: 'autonomous' },
          { name: 'Collections', desc: 'Persistent automated reminders on past due.', skills: ['overdue-chaser'], level: 'assisted' },
        ],
      },
      {
        name: 'Reporting',
        jobs: [
          { name: 'Revenue Reporting', desc: 'ARR, MRR, churn, and cash trajectory.', skills: ['revenue-reporter'], level: 'autonomous' },
          { name: 'Goal Pacing', desc: 'Monthly pacing against fiscal target.', skills: ['goal-pacer'], level: 'autonomous' },
        ],
      },
      {
        name: 'Finance Ops',
        jobs: [
          { name: 'Cash-Flow Forecasting', desc: 'Project runway under multiple burn scenarios.', skills: ['runway-projector'], level: 'assisted' },
          { name: 'Budget Tracking', desc: 'Audit departmental burn against allocations.', skills: ['budget-auditor'], level: 'autonomous' },
        ],
      },
      {
        name: 'Records',
        jobs: [
          { name: 'CRM Sync', desc: 'Two-way sync between accounting and CRM.', skills: ['crm-syncer'], level: 'autonomous' },
          { name: 'Expense Categorization', desc: 'Tag receipts and parse card transactions.', skills: ['receipt-tagger'], level: 'assisted' },
          { name: 'Document Filing & Retrieval', desc: 'Semantic tag and archive of corporate docs.', skills: ['doc-archiver'], level: 'autonomous' },
          { name: 'Contract Lifecycle', desc: 'Track clauses, expiration dates, renew dates.', skills: ['contract-watcher'], level: 'assisted' },
          { name: 'Entity Compliance', desc: 'Schedule corporate filings and tax audits.', skills: ['compliance-scheduler'], level: 'manual' },
        ],
      },
      {
        name: 'Office',
        jobs: [
          { name: 'Calendar Management', desc: 'Executive calendar defense and buffers.', skills: ['calendar-defender'], level: 'autonomous' },
          { name: 'Email Triage', desc: 'Highlight VIP emails and filter bulk noise.', skills: ['vip-triager'], level: 'autonomous' },
        ],
      },
      {
        name: 'Talent',
        jobs: [
          { name: 'Candidate Sourcing', desc: 'Source candidates across GitHub & LinkedIn.', skills: ['candidate-sourcer'], level: 'manual' },
          { name: 'Screening & Scheduling', desc: 'Screen resumes and schedule interviews.', skills: ['interview-scheduler'], level: 'assisted' },
          { name: 'Onboarding & Training', desc: 'Dispatch 30-day employee onboarding.', skills: ['hire-onboarder'], level: 'autonomous' },
          { name: 'HR & Policy Assistant', desc: 'Answer policy and PTO questions.', skills: ['policy-answerer'], level: 'assisted' },
        ],
      },
    ],
  },
];

/* Deterministic PRNG */
function createSeededRandom(seedInit = 42) {
  let s = seedInit;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

/* =========================================================================
   TREE FAN GEOMETRY
   ========================================================================= */
const N_DEPTS = TREE_DATA.length; // 7
const W_STEP = 360 / N_DEPTS; // ~51.42857 deg
const R_ROOT = 240; // Inner Queen Orbit
const D_NAME = 730; // Outside the expanded root tips (tips end at r=680)
const LINE_PITCH = 880; // Ample horizontal pitch in row mode for wide root canopies

interface ComputedJobNode {
  job: RawJob;
  deptName: string;
  deptColor: string;
  x: number;
  y: number;
  px: number;
  py: number;
  lit: number;
  level: string;
}

interface ComputedFunctionBranch {
  fn: RawFunction;
  ex: number;
  ey: number;
  sx: number;
  sy: number;
  jobs: ComputedJobNode[];
}

interface ComputedDeptTree {
  dept: RawDepartment;
  index: number;
  branches: ComputedFunctionBranch[];
  paths: { x0: number; y0: number; x1: number; y1: number; op: number }[];
}

function computeDepartmentGeometry(): ComputedDeptTree[] {
  // Angular sector span per department: 42 deg (leaves 9.4 deg gap between adjacent departments)
  const SPAN = (42 * Math.PI) / 180;
  const P = (r: number, a: number) => [r * Math.sin(a), -r * Math.cos(a)];

  return TREE_DATA.map((dom, di) => {
    const paths: { x0: number; y0: number; x1: number; y1: number; op: number }[] = [];
    const branches: ComputedFunctionBranch[] = [];
    const nf = dom.functions.length;

    dom.functions.forEach((fn, fi) => {
      // Primary radial angle of this function branch
      const fnAngle = -SPAN / 2 + ((fi + 0.5) / nf) * SPAN;

      // Function hub position: reaches outward to r = 68 - 84px from Queen root
      const rHub = 72 + (fi % 2) * 12;
      const [ex, ey] = P(rHub, fnAngle);
      const [sx2, sy2] = P(34, fnAngle); // Edge of Queen manager icon (radius 32px)

      // Main trunk line from Queen icon to Function hub
      paths.push({ x0: sx2, y0: sy2, x1: ex, y1: ey, op: 0.45 });

      const jobNodes: ComputedJobNode[] = [];
      const jobs = fn.jobs;

      // Sub-branch angular spread for this function's root fan
      const subSpan = (SPAN / nf) * 0.44;

      // Dendritic Tree Root Layout:
      // Organically distribute jobs into branching stems, lateral roots, and deep taproot tips
      jobs.forEach((job, ji) => {
        let r = 160;
        let angle = fnAngle;
        let parentX = ex;
        let parentY = ey;

        if (ji === 0) {
          // Primary junction node branching off function hub
          r = 145 + (fi % 2) * 15;
          angle = fnAngle + (fi % 2 === 0 ? 0.015 : -0.015);
          parentX = ex;
          parentY = ey;
        } else if (ji === 1) {
          // Left lateral root branch
          r = 230 + ((fi + ji) % 3) * 16;
          angle = fnAngle - subSpan * 0.9;
          const p0 = jobNodes[0] || { x: ex, y: ey };
          parentX = p0.x;
          parentY = p0.y;
        } else if (ji === 2) {
          // Right lateral root branch
          r = 265 + ((fi + ji) % 3) * 20;
          angle = fnAngle + subSpan * 0.9;
          const p0 = jobNodes[0] || { x: ex, y: ey };
          parentX = p0.x;
          parentY = p0.y;
        } else if (ji === 3) {
          // Deep root tip A extending along left branch
          r = 345 + ((fi + ji) % 2) * 22;
          angle = fnAngle - subSpan * 1.15;
          const p1 = jobNodes[1] || jobNodes[0] || { x: ex, y: ey };
          parentX = p1.x;
          parentY = p1.y;
        } else if (ji === 4) {
          // Deep taproot B extending along right branch
          r = 390 + ((fi + ji) % 2) * 25;
          angle = fnAngle + subSpan * 1.1;
          const p2 = jobNodes[2] || jobNodes[0] || { x: ex, y: ey };
          parentX = p2.x;
          parentY = p2.y;
        } else if (ji === 5) {
          // Deep central apex shoot extending farthest outward
          r = 430 + (fi % 2) * 15;
          angle = fnAngle + (fi % 2 === 0 ? 0.025 : -0.025);
          const pRoot = jobNodes[3] || jobNodes[0] || { x: ex, y: ey };
          parentX = pRoot.x;
          parentY = pRoot.y;
        } else {
          // Additional deep terminal twigs
          r = 435 + ji * 8;
          angle = fnAngle + (ji % 2 ? -subSpan * 0.6 : subSpan * 0.6);
          const pPrev = jobNodes[ji - 1] || { x: ex, y: ey };
          parentX = pPrev.x;
          parentY = pPrev.y;
        }

        const [jx, jy] = P(r, angle);
        const lit = job.level === 'autonomous' ? 0.48 : job.level === 'assisted' ? 0.32 : 0.18;

        // Path connecting parent to this root node
        paths.push({ x0: parentX, y0: parentY, x1: jx, y1: jy, op: lit });

        jobNodes.push({
          job,
          deptName: dom.name,
          deptColor: dom.color,
          x: jx,
          y: jy,
          px: parentX,
          py: parentY,
          lit,
          level: job.level || 'autonomous',
        });
      });

      branches.push({ fn, ex, ey, sx: sx2, sy: sy2, jobs: jobNodes });
    });

    // Add delicate lateral mycelial / root filaments between adjacent function branches
    for (let bi = 0; bi < branches.length - 1; bi++) {
      const bA = branches[bi];
      const bB = branches[bi + 1];
      if (bA.jobs.length >= 2 && bB.jobs.length >= 2) {
        const nodeA = bA.jobs[1];
        const nodeB = bB.jobs[1];
        paths.push({ x0: nodeA.x, y0: nodeA.y, x1: nodeB.x, y1: nodeB.y, op: 0.16 });
      }
      if (bA.jobs.length >= 4 && bB.jobs.length >= 4) {
        const nodeA4 = bA.jobs[3];
        const nodeB4 = bB.jobs[2];
        paths.push({ x0: nodeA4.x, y0: nodeA4.y, x1: nodeB4.x, y1: nodeB4.y, op: 0.12 });
      }
    }

    return { dept: dom, index: di, branches, paths };
  });
}

/* =========================================================================
   COMPONENT PROPS & MAIN IMPLEMENTATION
   ========================================================================= */
interface SkillTreeConstellationProps {
  onSwitchTab?: (tab: 'map' | 'dashboards' | 'chart') => void;
  activeTab?: 'map' | 'dashboards' | 'chart';
}

export default function SkillTreeConstellation({
  onSwitchTab,
  activeTab = 'map',
}: SkillTreeConstellationProps) {
  // Wheel rotation angle state (degrees): 180° sets Sales or bottom dept
  const [wheelA, setWheelA] = useState(180);

  // Layout morph factor: e=1 (360° circular wheel), e=0 (horizontal straight row)
  const [eFactor, setEFactor] = useState(1.0);
  const [targetE, setTargetE] = useState(1.0);

  // Window size tracking & zoom controls to perfectly fit any screen
  const [windowSize, setWindowSize] = useState({
    width: typeof window !== 'undefined' ? window.innerWidth : 1440,
    height: typeof window !== 'undefined' ? window.innerHeight : 900,
  });
  const [userZoom, setUserZoom] = useState(1.0);

  useEffect(() => {
    const handleResize = () => {
      setWindowSize({ width: window.innerWidth, height: window.innerHeight });
    };
    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  // Compute responsive fit scale so entire constellation covers full screen beautifully
  const responsiveScale = useMemo(() => {
    // Clearances: 80px horizontal margin, 130px vertical clearance (64px header + bottom controls)
    const availW = Math.max(320, windowSize.width - 80);
    const availH = Math.max(320, windowSize.height - 130);

    // Total bounding diameter with outer department name pills (r=730) is ~1540px
    const fitWheel = Math.min(availW / 1540, availH / 1540) * 0.96;

    // Auto-clamp so the expanded tree roots generously cover the screen
    const wheelScale = Math.max(0.35, Math.min(0.72, fitWheel)) * userZoom;

    // In horizontal row mode: keep original 100% size, gracefully scaling only on small laptop heights
    const rowFit = Math.min(1.0, (availH - 50) / 460);
    const rowScale = Math.max(0.70, rowFit) * userZoom;

    return eFactor * wheelScale + (1 - eFactor) * rowScale;
  }, [windowSize, userZoom, eFactor]);

  // Drawer selected node & hover state
  const [selectedDrawerNode, setSelectedDrawerNode] = useState<SkillNode | null>(null);
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);
  const [hoveredDept, setHoveredDept] = useState<string | null>(null);
  const [introBloomed, setIntroBloomed] = useState(false);

  // Queen Manager Zoomed Department View & Bloom State
  const [openedDept, setOpenedDept] = useState<RawDepartment | null>(null);
  const [bloomActive, setBloomActive] = useState(false);
  const [deptPan, setDeptPan] = useState({ x: 0, y: 0 });
  const [deptZoom, setDeptZoom] = useState(1.0);
  const isPanningDeptRef = useRef(false);
  const deptPanStartRef = useRef({ x: 0, y: 0 });
  const deptInitialPanRef = useRef({ x: 0, y: 0 });

  const handleOpenDept = useCallback((dept: RawDepartment) => {
    const di = TREE_DATA.findIndex((d) => d.name === dept.name);
    if (di !== -1) {
      setWheelA(180 - di * W_STEP);
    }
    setOpenedDept(dept);
    setBloomActive(false);
    setDeptPan({ x: 0, y: 0 });
    setDeptZoom(1.0);
    const timer = setTimeout(() => {
      setBloomActive(true);
    }, 45);
    return () => clearTimeout(timer);
  }, []);

  const handleCloseDept = useCallback(() => {
    setBloomActive(false);
    const timer = setTimeout(() => {
      setOpenedDept(null);
    }, 380);
    return () => clearTimeout(timer);
  }, []);

  const stepOpenedDept = useCallback(
    (dir: 1 | -1) => {
      if (!openedDept) return;
      const curIdx = TREE_DATA.findIndex((d) => d.name === openedDept.name);
      const nextIdx = (curIdx + dir + N_DEPTS) % N_DEPTS;
      handleOpenDept(TREE_DATA[nextIdx]);
    },
    [openedDept, handleOpenDept]
  );

  // Spacious Zoomed Network Geometry (Pixel-perfect match to user reference screenshot)
  const bloomGeometry = useMemo(() => {
    if (!openedDept) return null;

    // Start node at bottom center
    const startNode = {
      x: -20,
      y: 310,
      label: 'START HERE',
    };

    // Predetermined spacious coordinates for the 5 functions centered around (0, 0)
    // Branch 1 (Lead Sourcing) is centered directly at (0, 0), matching the screenshot!
    const branchCoords = [
      // Branch 0: Left function (e.g. Targeting)
      [
        { x: -340, y: 140 },
        { x: -420, y: 20 },
        { x: -480, y: -130 },
        { x: -540, y: -280 },
        { x: -590, y: -380 },
        { x: -630, y: -460 },
      ],
      // Branch 1: Center-Left function (e.g. Lead Sourcing — EXACT MATCH TO SCREENSHOT)
      [
        { x: 95, y: 195 },     // Database Mining
        { x: 0, y: 0 },        // Web & Maps Scraping (Lead Sourcing Manager)
        { x: -215, y: 25 },    // Social Mining
        { x: -265, y: -215 },  // List Building
        { x: -310, y: -330 },
        { x: -350, y: -420 },
      ],
      // Branch 2: Center-Right function (e.g. Enrichment — EXACT MATCH TO SCREENSHOT)
      [
        { x: 165, y: 120 },    // Contact Enrichment
        { x: 195, y: -10 },    // Email Verification
        { x: 140, y: -160 },   // Account Enrichment
        { x: 235, y: -290 },   // Fit Scoring
        { x: 280, y: -390 },
        { x: 320, y: -470 },
      ],
      // Branch 3: Right function (e.g. Outreach Writing)
      [
        { x: 320, y: 140 },    // Personalization Research
        { x: 375, y: 20 },     // Cold Email Drafting (Outreach Manager)
        { x: 420, y: -90 },    // LinkedIn Messaging
        { x: 465, y: -190 },   // Proof Matching
        { x: 510, y: -290 },   // Cold-Call Scripting
        { x: 555, y: -390 },   // Video Prospecting
      ],
      // Branch 4: Far-Right function (e.g. Sequencing & Send)
      [
        { x: 490, y: 170 },    // Campaign Orchestration
        { x: 550, y: 55 },     // Campaign Launch
        { x: 600, y: -65 },    // Deliverability
        { x: 650, y: -180 },   // Send Optimization
        { x: 700, y: -280 },
        { x: 740, y: -360 },
      ],
    ];

    const categoryHeaders = [
      { x: -540, y: -320 },
      { x: -265, y: -255 },
      { x: 235, y: -330 },
      { x: 555, y: -430 },
      { x: 650, y: -220 },
    ];

    const branches = openedDept.functions.map((fn, bi) => {
      const coords = branchCoords[bi] || branchCoords[0];
      const catPos = categoryHeaders[bi] || { x: 0, y: -400 };

      const nodes = fn.jobs.map((job, ji) => {
        const c = coords[ji] || { x: coords[coords.length - 1].x + 30 * ji, y: coords[coords.length - 1].y - 50 * ji };
        const isManager = (bi === 1 && ji === 1) || (bi !== 1 && ji === 1);
        const managerTitle = `${fn.name} Manager`;

        return {
          job,
          ji,
          bi,
          targetX: c.x,
          targetY: c.y,
          isManager,
          managerTitle,
        };
      });

      return {
        fn,
        bi,
        nodes,
        catX: catPos.x,
        catY: catPos.y,
      };
    });

    // Build intra-branch and inter-branch connecting links
    const links: { id: string; x0: number; y0: number; x1: number; y1: number; isCross?: boolean }[] = [];

    // 1. Links from START HERE to first job of each function
    branches.forEach((b) => {
      if (b.nodes.length > 0) {
        links.push({
          id: `start-to-${b.bi}`,
          x0: startNode.x,
          y0: startNode.y,
          x1: b.nodes[0].targetX,
          y1: b.nodes[0].targetY,
        });
      }
    });

    // 2. Sequential intra-branch links (node 0 -> 1 -> 2 -> 3)
    branches.forEach((b) => {
      for (let i = 0; i < b.nodes.length - 1; i++) {
        links.push({
          id: `branch-${b.bi}-link-${i}`,
          x0: b.nodes[i].targetX,
          y0: b.nodes[i].targetY,
          x1: b.nodes[i + 1].targetX,
          y1: b.nodes[i + 1].targetY,
        });
      }
    });

    // 3. Cross-branch mesh links (matching screenshot!)
    // Web & Maps Scraping (0, 0) connects to Contact Enrichment and Email Verification
    const b1 = branches[1];
    const b2 = branches[2];
    const b0 = branches[0];
    const b3 = branches[3];

    if (b1 && b2 && b1.nodes.length >= 2 && b2.nodes.length >= 2) {
      // (0, 0) -> Contact Enrichment
      links.push({
        id: `cross-b1m-to-b2-0`,
        x0: b1.nodes[1].targetX,
        y0: b1.nodes[1].targetY,
        x1: b2.nodes[0].targetX,
        y1: b2.nodes[0].targetY,
        isCross: true,
      });
      // (0, 0) -> Email Verification
      links.push({
        id: `cross-b1m-to-b2-1`,
        x0: b1.nodes[1].targetX,
        y0: b1.nodes[1].targetY,
        x1: b2.nodes[1].targetX,
        y1: b2.nodes[1].targetY,
        isCross: true,
      });
      // Database Mining -> Contact Enrichment
      links.push({
        id: `cross-b1-0-to-b2-0`,
        x0: b1.nodes[0].targetX,
        y0: b1.nodes[0].targetY,
        x1: b2.nodes[0].targetX,
        y1: b2.nodes[0].targetY,
        isCross: true,
      });
    }

    if (b2 && b3 && b2.nodes.length >= 2 && b3.nodes.length >= 2) {
      // Email Verification -> Outreach Manager
      links.push({
        id: `cross-b2-to-b3`,
        x0: b2.nodes[1].targetX,
        y0: b2.nodes[1].targetY,
        x1: b3.nodes[1].targetX,
        y1: b3.nodes[1].targetY,
        isCross: true,
      });
    }

    if (b1 && b0 && b1.nodes.length >= 3 && b0.nodes.length >= 2) {
      // Social Mining -> Targeting Manager
      links.push({
        id: `cross-b1-to-b0`,
        x0: b1.nodes[2].targetX,
        y0: b1.nodes[2].targetY,
        x1: b0.nodes[1].targetX,
        y1: b0.nodes[1].targetY,
        isCross: true,
      });
    }

    return { branches, startNode, links };
  }, [openedDept]);

  // Drag interaction state
  const isDraggingRef = useRef(false);
  const dragStartXRef = useRef(0);
  const dragStartWheelTRef = useRef(180);
  const totalDragDistRef = useRef(0);

  const containerRef = useRef<HTMLDivElement>(null);
  const computedDepts = useMemo(() => computeDepartmentGeometry(), []);

  // Focused department is whichever department is currently closest to the bottom (180°)
  const focusedIdx = useMemo(() => {
    return ((Math.round((180 - wheelA) / W_STEP) % N_DEPTS) + N_DEPTS) % N_DEPTS;
  }, [wheelA]);

  // Starfield
  const stars = useMemo(() => {
    const rng = createSeededRandom(108);
    return Array.from({ length: 180 }).map((_, i) => ({
      id: i,
      left: `${(rng() * 100).toFixed(1)}%`,
      top: `${(rng() * 100).toFixed(1)}%`,
      size: rng() < 0.85 ? 1.5 : 2.5,
      opacity: (0.15 + rng() * 0.45).toFixed(2),
      delay: (rng() * 6).toFixed(1),
      duration: (5 + rng() * 5).toFixed(1),
    }));
  }, []);

  // Central Hub Galaxy data (Vibrant multi-colored constellation from frame 12)
  const hubData = useMemo(() => {
    const rng = createSeededRandom(777);
    const DCOL = ['#FF6584', '#00F0FF', '#FF9D5C', '#A78BFA', '#FACC15', '#E9E4D6', '#5EEAD4'];
    const pickC = () => DCOL[Math.floor(rng() * DCOL.length)];

    // 140 Colorful Free Dots
    const freeDots = Array.from({ length: 140 }).map((_, i) => {
      const a = rng() * Math.PI * 2;
      const r = 112 * Math.sqrt(rng());
      return {
        id: `fd-${i}`,
        x: r * Math.cos(a),
        y: r * Math.sin(a),
        r: 0.9 + rng() * 1.4,
        fill: pickC(),
        op: 0.35 + rng() * 0.6,
        pulse: rng() < 0.35,
        delay: -(rng() * 4).toFixed(1),
      };
    });

    // 55 Rim Dots
    const rimDots = Array.from({ length: 55 }).map((_, i) => {
      const a = rng() * Math.PI * 2;
      const r = 96 + rng() * 17;
      return {
        id: `rd-${i}`,
        x: r * Math.cos(a),
        y: r * Math.sin(a),
        r: 0.8 + rng() * 1.1,
        fill: pickC(),
        op: 0.4 + rng() * 0.5,
        pulse: rng() < 0.3,
        delay: -(rng() * 4).toFixed(1),
      };
    });

    // Burst Hubs
    const makeBurst = (cx: number, cy: number, n: number, spread: number) => {
      const edges: { x0: number; y0: number; x1: number; y1: number; op: number }[] = [];
      const dots: { x: number; y: number; r: number; fill: string; op: number; pulse: boolean }[] = [];
      for (let i = 0; i < n; i++) {
        const a = rng() * Math.PI * 2;
        const r = spread * (0.35 + rng() * 0.65);
        const x = cx + r * Math.cos(a);
        const y = cy + r * Math.sin(a);
        edges.push({ x0: cx, y0: cy, x1: x, y1: y, op: 0.22 + rng() * 0.15 });
        dots.push({ x, y, r: 1.2 + rng() * 1.4, fill: pickC(), op: 0.65 + rng() * 0.35, pulse: rng() < 0.4 });
      }
      return { edges, dots };
    };

    const b1 = makeBurst(-20, -15, 32, 54);
    const b2 = makeBurst(17, 19, 38, 60);

    // 11 Constellation satellite clusters
    const clusters: {
      cx: number;
      cy: number;
      dur: string;
      del: string;
      dots: { x: number; y: number; r: number; fill: string; op: number }[];
      edges: { x0: number; y0: number; x1: number; y1: number }[];
    }[] = [];
    const cCenters: [number, number][] = [];

    for (let k = 0; k < 11; k++) {
      const a = (k / 11) * Math.PI * 2 + rng() * 0.5;
      const R = 54 + rng() * 42;
      const cx = R * Math.cos(a);
      const cy = R * Math.sin(a);
      cCenters.push([cx, cy]);

      const cDots = [{ x: cx, y: cy, r: 1.8 + rng(), fill: pickC(), op: 0.9 }];
      const cEdges: { x0: number; y0: number; x1: number; y1: number }[] = [];
      const m = 5 + Math.floor(rng() * 7);
      const base = rng() * Math.PI * 2;
      const span = Math.PI * (0.7 + rng() * 1.3);

      for (let i = 0; i < m; i++) {
        const aa = base + (span * i) / m + (rng() - 0.5) * 0.2;
        const rr = 6.5 + rng() * 9;
        const x = cx + rr * Math.cos(aa);
        const y = cy + rr * Math.sin(aa);
        cEdges.push({ x0: cx, y0: cy, x1: x, y1: y });
        cDots.push({ x, y, r: 1.0 + rng() * 1.1, fill: pickC(), op: 0.55 + rng() * 0.4 });
      }

      clusters.push({
        cx,
        cy,
        dur: (9 + rng() * 8).toFixed(1),
        del: (-rng() * 9).toFixed(1),
        dots: cDots,
        edges: cEdges,
      });
    }

    // Long-range cross links
    const xlinks: { x0: number; y0: number; x1: number; y1: number; op: number }[] = [];
    for (let k = 0; k < 8; k++) {
      const p1 = cCenters[Math.floor(rng() * cCenters.length)];
      const p2 = cCenters[Math.floor(rng() * cCenters.length)];
      if (p1 !== p2) {
        xlinks.push({ x0: p1[0], y0: p1[1], x1: p2[0], y1: p2[1], op: 0.12 + rng() * 0.08 });
      }
    }

    return { freeDots, rimDots, b1, b2, clusters, xlinks };
  }, []);

  // Entry bloom animation
  useEffect(() => {
    const timer = setTimeout(() => setIntroBloomed(true), 150);
    return () => clearTimeout(timer);
  }, []);

  // Smooth morph loop for caterpillar fold (only runs when targetE changes)
  useEffect(() => {
    if (Math.abs(targetE - eFactor) < 0.005) return;
    let frameId: number;
    const update = () => {
      setEFactor((prev) => {
        const diff = targetE - prev;
        if (Math.abs(diff) < 0.005) return targetE;
        frameId = requestAnimationFrame(update);
        return prev + diff * 0.16;
      });
    };
    frameId = requestAnimationFrame(update);
    return () => cancelAnimationFrame(frameId);
  }, [targetE, eFactor]);

  // Pointer drag event handlers to SPIN the wheel or pan the row
  const handlePointerDown = (e: React.PointerEvent) => {
    isDraggingRef.current = true;
    dragStartXRef.current = e.clientX;
    dragStartWheelTRef.current = wheelA;
    totalDragDistRef.current = 0;
  };

  const handlePointerMove = (e: React.PointerEvent) => {
    if (!isDraggingRef.current) return;
    const dx = e.clientX - dragStartXRef.current;
    totalDragDistRef.current += Math.abs(dx);

    if (eFactor > 0.5) {
      // In 360° radial circle mode: dragging left/right spins the wheel!
      setWheelA(dragStartWheelTRef.current + dx * 0.35);
    } else {
      // In row mode: direct 1:1 smooth drag of carousel!
      setWheelA(dragStartWheelTRef.current + (dx / (LINE_PITCH * responsiveScale)) * W_STEP);
    }
  };

  const handlePointerUp = () => {
    isDraggingRef.current = false;
    if (eFactor <= 0.5) {
      // Magnetic snap to nearest department in row mode
      const nearestStep = Math.round((180 - wheelA) / W_STEP);
      setWheelA(180 - nearestStep * W_STEP);
    }
  };

  // Bottom chevron navigation (always moves in clean steps of 1 department, hardware-accelerated)
  const stepPrev = useCallback(() => {
    setWheelA((prev) => {
      const curStep = Math.round((180 - prev) / W_STEP);
      return 180 - (curStep - 1) * W_STEP;
    });
  }, []);

  const stepNext = useCallback(() => {
    setWheelA((prev) => {
      const curStep = Math.round((180 - prev) / W_STEP);
      return 180 - (curStep + 1) * W_STEP;
    });
  }, []);

  // Mouse wheel listener
  const handleWheel = useCallback(
    (e: React.WheelEvent) => {
      if (selectedDrawerNode) return;
      const delta = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;

      if (eFactor > 0.5) {
        // Spin wheel with trackpad horizontal scroll or shift+wheel
        if (Math.abs(e.deltaX) > 15) {
          setWheelA((prev) => prev - e.deltaX * 0.25);
        } else if (delta > 35) {
          // Scroll down unrolls into row
          setTargetE(0.0);
        }
      } else {
        // In row mode: scroll up wraps back into orbit
        if (delta < -45 && e.deltaY < -35) {
          setTargetE(1.0);
        } else if (Math.abs(delta) > 30) {
          if (delta > 0) stepNext();
          else stepPrev();
        }
      }
    },
    [eFactor, selectedDrawerNode, stepNext, stepPrev]
  );

  // Arrow key & Escape navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        if (selectedDrawerNode) {
          setSelectedDrawerNode(null);
        } else if (openedDept) {
          handleCloseDept();
        }
        return;
      }
      if (selectedDrawerNode) return;
      if (e.key === 'ArrowLeft') {
        if (openedDept) stepOpenedDept(-1);
        else stepPrev();
      } else if (e.key === 'ArrowRight') {
        if (openedDept) stepOpenedDept(1);
        else stepNext();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [selectedDrawerNode, openedDept, handleCloseDept, stepOpenedDept, stepPrev, stepNext]);

  // Open job in drawer
  const openJobInDrawer = useCallback((job: RawJob, deptName: string, deptColor: string) => {
    if (totalDragDistRef.current > 12) return; // Ignore drag clicks
    const skillNode: SkillNode = {
      id: `${deptName.toLowerCase()}-${job.name.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`,
      name: job.name,
      department: deptName,
      cluster: `${deptName.toUpperCase()} · POD`,
      icon: 'Sparkles',
      categoryTag:
        job.level === 'autonomous'
          ? 'FULLY AUTONOMOUS AGENT'
          : job.level === 'assisted'
          ? 'HUMAN-ASSISTED CO-PILOT'
          : 'HUMAN-IN-THE-LOOP',
      summary: job.desc,
      skillDownload: `${job.skills.length} runnable skill file${job.skills.length > 1 ? 's' : ''} · ready to deploy`,
      breaksInto: job.skills,
      wiredInto: `${deptName} Core Mesh · P2P State Vector · FastBridge`,
      buildsOn: 'Node Zero Knowledge Base',
      whatItReplaces: `Manual repetitive ${job.name} operations. Replaces manual human overhead with cryptographic trust verification.`,
      ladder: {
        humanLed: 'Manual human process prone to fatigue and delays.',
        humanAssisted: 'AI agent drafts and scaffolds; human confirms high-stakes actions.',
        fullyAutonomous: 'Continuous real-time autonomous execution monitored by cryptographic trust attestations.',
      },
      theHuman: 'Human audits output quality and guides strategic steering while AI agents handle real-time execution.',
      buildNotes: `Production-ready agent module verified against SynapseOS Nash equilibrium benchmark.`,
      takeTheSkill: {
        name: `${job.name} Skill File`,
        description: `Autonomous runnable protocol for ${job.name}.`,
        skillFile: `${job.name.toLowerCase().replace(/[^a-z0-9]+/g, '_')}.skill.md`,
      },
      status: 'LIVE',
    };
    setSelectedDrawerNode(skillNode);
  }, []);

  return (
    <div
      ref={containerRef}
      onWheel={handleWheel}
      onPointerDown={handlePointerDown}
      onPointerMove={handlePointerMove}
      onPointerUp={handlePointerUp}
      onPointerLeave={handlePointerUp}
      style={{
        position: 'relative',
        width: '100%',
        height: '100vh',
        overflow: 'hidden',
        background: '#0B0E17',
        backgroundImage:
          'radial-gradient(circle at 50% 50%, rgba(32, 44, 76, 0.48) 0%, rgba(14, 18, 28, 0.88) 58%, #080B12 100%), radial-gradient(circle, rgba(233, 228, 214, 0.05) 1px, transparent 1px)',
        backgroundSize: '100% 100%, 28px 28px',
        color: '#E9E4D6',
        fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
        userSelect: 'none',
        cursor: isDraggingRef.current ? 'grabbing' : 'grab',
      }}
    >
      {/* ── CSS KEYFRAMES & STYLES ── */}
      <style>{`
        @keyframes twinkle { 0%,100% { opacity: 0.55; transform: scale(1); } 50% { opacity: 0.12; transform: scale(0.8); } }
        @keyframes hspin { to { transform: rotate(360deg); } }
        @keyframes hdrift { from { transform: translate(2.2px, -2.6px); } to { transform: translate(-2.2px, 2.6px); } }
        @keyframes bpulse { 0%, 100% { opacity: 0.95; } 50% { opacity: 0.25; } }
        @keyframes npulse { 0%, 100% { opacity: 1; r: 5.2px; } 50% { opacity: 0.7; r: 7.2px; } }
        @keyframes chevnudge { 0%, 100% { transform: translateX(0); } 50% { transform: translateX(var(--nx, -4px)); } }

        .bgstar { position: absolute; border-radius: 50%; background: #CDC9E0; animation: twinkle 6s ease-in-out infinite; }
        .spinslow { animation: hspin 170s linear infinite; transform-origin: 0 0; }
        .drift { animation: hdrift 12s ease-in-out infinite alternate; }
        .bn { animation: bpulse 3.2s ease-in-out infinite; }
        .nucleus { animation: npulse 2.6s ease-in-out infinite; }

        .tree-node-interactive {
          transition: transform 0.22s cubic-bezier(0.2, 0.9, 0.3, 1.2), box-shadow 0.22s ease;
        }
        .tree-node-interactive:hover {
          transform: scale(1.4) !important;
          z-index: 50 !important;
        }

        .rootb-glow {
          transition: transform 0.25s ease, box-shadow 0.25s ease;
        }
        .rootb-glow:hover {
          transform: scale(1.15);
        }

        @keyframes portalBloom {
          0% {
            transform: scale(0) rotate(-15deg);
            opacity: 0;
            filter: brightness(2) blur(3px);
          }
          65% {
            transform: scale(1.18) rotate(3deg);
            opacity: 1;
            filter: brightness(1.2) blur(0px);
          }
          100% {
            transform: scale(1) rotate(0deg);
            opacity: 1;
            filter: brightness(1) blur(0px);
          }
        }

        @keyframes portalRippleWave {
          0% {
            transform: scale(0.6);
            opacity: 0.9;
          }
          100% {
            transform: scale(2.2);
            opacity: 0;
          }
        }

        .portal-ripple {
          position: absolute;
          left: 50%;
          top: 50%;
          width: 54px;
          height: 54px;
          margin: -27px 0 0 -27px;
          border-radius: 50%;
          border: 1.5px solid rgba(255, 255, 255, 0.7);
          pointer-events: none;
          animation: portalRippleWave 0.85s cubic-bezier(0.1, 0.8, 0.3, 1) both;
        }
      `}</style>

      {/* ── TWINKLING STARFIELD ── */}
      <div
        id="stars"
        style={{
          position: 'fixed',
          inset: -100,
          pointerEvents: 'none',
          opacity: introBloomed ? 1 : 0,
          transition: 'opacity 1.5s ease',
          zIndex: 1,
        }}
      >
        {stars.map((s) => (
          <div
            key={s.id}
            className="bgstar"
            style={{
              left: s.left,
              top: s.top,
              width: s.size,
              height: s.size,
              opacity: s.opacity,
              animationDelay: `${s.delay}s`,
              animationDuration: `${s.duration}s`,
            }}
          />
        ))}
      </div>

      {/* ── CELESTIAL PLUS COORDINATE GRID BACKGROUND ── */}
      <svg
        style={{
          position: 'fixed',
          inset: 0,
          width: '100%',
          height: '100%',
          pointerEvents: 'none',
          zIndex: 2,
          opacity: 0.35,
        }}
      >
        <defs>
          <pattern id="celestial-cross-grid" width="44" height="44" patternUnits="userSpaceOnUse">
            {/* Fine coordinate crosshair '+' mark matching user reference */}
            <path
              d="M 22 19 L 22 25 M 19 22 L 25 22"
              stroke="rgba(233, 228, 214, 0.28)"
              strokeWidth="0.75"
            />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#celestial-cross-grid)" />
      </svg>

      {/* ── TOP HEADER / CHROME ([ MAP ] [ DASHBOARDS ] [ CHART ]) ── */}
      <header
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          height: 64,
          padding: '0 28px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          zIndex: 100,
          background: 'linear-gradient(180deg, rgba(14,17,24,0.85) 0%, rgba(14,17,24,0) 100%)',
          backdropFilter: 'blur(10px)',
          pointerEvents: 'auto',
        }}
      >
        {/* Left: Brand Title or Back to 360° Orbit Button */}
        {openedDept ? (
          <button
            onClick={handleCloseDept}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 8,
              padding: '7px 18px',
              borderRadius: 999,
              background: 'rgba(14, 18, 28, 0.92)',
              border: `1.5px solid ${openedDept.color}`,
              color: '#FFFFFF',
              fontSize: 11,
              fontFamily: "'Plus Jakarta Sans', monospace",
              fontWeight: 800,
              letterSpacing: '0.14em',
              cursor: 'pointer',
              backdropFilter: 'blur(12px)',
              boxShadow: `0 0 20px ${openedDept.color}44, 0 4px 14px rgba(0,0,0,0.6)`,
              transition: 'all 0.2s ease',
            }}
          >
            <span style={{ fontSize: 13, color: openedDept.color }}>←</span>
            <span>ALL DEPARTMENTS (360° ORBIT)</span>
          </button>
        ) : (
          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
            <div
              style={{
                fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
                fontSize: 18,
                letterSpacing: '0.14em',
                fontWeight: 800,
                color: '#E9E4D6',
                textTransform: 'uppercase',
              }}
            >
              SynapseOS
            </div>
            <span
              style={{
                fontSize: 10,
                fontFamily: 'monospace',
                letterSpacing: '0.12em',
                color: '#C58B5F',
                padding: '2px 8px',
                borderRadius: 4,
                background: 'rgba(197, 139, 95, 0.12)',
                border: '1px solid rgba(197, 139, 95, 0.3)',
              }}
            >
              P2P WORKFORCE MESH
            </span>
          </div>
        )}

        {/* Center: Exact Pill Switch [ MAP ] [ DASHBOARDS ] [ CHART ] or Active Department Badge */}
        {openedDept ? (
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              background: 'rgba(14, 17, 24, 0.92)',
              border: `1px solid ${openedDept.color}66`,
              borderRadius: 999,
              padding: '5px 18px',
              boxShadow: `0 0 20px ${openedDept.color}33`,
            }}
          >
            <span
              style={{
                width: 8,
                height: 8,
                borderRadius: '50%',
                background: openedDept.color,
                boxShadow: `0 0 10px ${openedDept.color}`,
              }}
            />
            <span
              style={{
                fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
                fontSize: 13,
                fontWeight: 800,
                letterSpacing: '0.2em',
                color: '#FFFFFF',
                textTransform: 'uppercase',
              }}
            >
              {openedDept.name}
            </span>
            <span style={{ fontSize: 10, color: 'rgba(233,228,214,0.3)' }}>·</span>
            <span style={{ fontSize: 10, letterSpacing: '0.1em', color: '#9AA0B8' }}>
              {openedDept.sub}
            </span>
          </div>
        ) : (
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              background: 'rgba(14, 17, 24, 0.88)',
              border: '1px solid rgba(233, 228, 214, 0.16)',
              borderRadius: 999,
              padding: '3px 4px',
              boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
            }}
          >
            {[
              { id: 'map', label: 'MAP' },
              { id: 'dashboards', label: 'DASHBOARDS' },
              { id: 'chart', label: 'CHART' },
            ].map((tab) => {
              const isTabActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => onSwitchTab?.(tab.id as any)}
                  style={{
                    padding: '6px 18px',
                    borderRadius: 999,
                    border: 'none',
                    background: isTabActive ? 'rgba(233, 228, 214, 0.16)' : 'transparent',
                    color: isTabActive ? '#E9E4D6' : '#8A8DA0',
                    fontSize: 11,
                    fontFamily: "'Plus Jakarta Sans', monospace",
                    fontWeight: 700,
                    letterSpacing: '0.12em',
                    cursor: 'pointer',
                    transition: 'all 0.18s ease',
                    boxShadow: isTabActive ? '0 1px 6px rgba(0,0,0,0.3)' : 'none',
                  }}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>
        )}

        {/* Right: Unroll / Wrap Mode Switch + 137 Active Agents Badge */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button
            onClick={() => setTargetE((prev) => (prev > 0.5 ? 0.0 : 1.0))}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 8,
              padding: '6px 14px',
              borderRadius: 8,
              background: targetE > 0.5 ? 'rgba(197, 139, 95, 0.15)' : 'rgba(233, 228, 214, 0.12)',
              border: '1px solid rgba(197, 139, 95, 0.4)',
              color: '#E9E4D6',
              fontSize: 10,
              fontFamily: "'Plus Jakarta Sans', monospace",
              fontWeight: 700,
              letterSpacing: '0.1em',
              cursor: 'pointer',
              transition: 'all 0.25s ease',
            }}
          >
            {targetE > 0.5 ? '✦ BREAK INTO HORIZONTAL ROW' : '✦ WRAP INTO 360° ORBIT'}
          </button>

          <span
            style={{
              fontSize: 10,
              fontFamily: 'monospace',
              fontWeight: 800,
              padding: '4px 10px',
              borderRadius: 999,
              background: 'rgba(233, 228, 214, 0.08)',
              border: '1px solid rgba(233, 228, 214, 0.18)',
              color: '#C58B5F',
            }}
          >
            137 AI AGENTS ACTIVE
          </span>
        </div>
      </header>

      {/* ── THE 360° CONSTELLATION WORLD VIEWPORT ── */}
      <div
        id="world"
        style={{
          position: 'absolute',
          left: '50%',
          top: eFactor > 0.5 ? 'calc(50% + 14px)' : '58%',
          transform: `translate(0px, ${
            eFactor * -10 + (1 - eFactor) * 20
          }px) scale(${openedDept ? (responsiveScale * 0.85).toFixed(4) : responsiveScale.toFixed(4)})`,
          transformOrigin: '0 0',
          opacity: openedDept ? 0 : 1,
          pointerEvents: openedDept ? 'none' : 'auto',
          transition: isDraggingRef.current
            ? 'none'
            : 'transform 0.45s cubic-bezier(0.2, 0.8, 0.25, 1), opacity 0.4s ease',
          zIndex: 10,
        }}
      >
        {/* ── THE VIBRANT LIVING CENTRAL HUB (#hub) ── */}
        <div
          id="hub"
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            display: eFactor <= 0.02 ? 'none' : 'block',
            opacity: Math.max(0, eFactor * 1.5 - 0.2),
            transform: `scale(${introBloomed ? 1 : 0.4})`,
            transition: 'opacity 0.4s ease, transform 0.8s cubic-bezier(0.2, 0.8, 0.25, 1)',
            pointerEvents: eFactor > 0.3 ? 'auto' : 'none',
            zIndex: 12,
          }}
        >
          {/* Authentic Core SVG Galaxy */}
          <svg
            className="core"
            viewBox="-122 -122 244 244"
            width="310"
            height="310"
            style={{ position: 'absolute', left: -155, top: -155, overflow: 'visible' }}
          >
            <g className="spinslow">
              {/* Free-floating memories (multicolored vibrant) */}
              {hubData.freeDots.map((d) => (
                <circle
                  key={d.id}
                  cx={d.x.toFixed(1)}
                  cy={d.y.toFixed(1)}
                  r={d.r.toFixed(1)}
                  fill={d.fill}
                  opacity={d.op}
                  className={d.pulse ? 'bn' : ''}
                  style={d.pulse ? { animationDelay: `${d.delay}s` } : undefined}
                />
              ))}

              {/* Denser rim band */}
              {hubData.rimDots.map((d) => (
                <circle
                  key={d.id}
                  cx={d.x.toFixed(1)}
                  cy={d.y.toFixed(1)}
                  r={d.r.toFixed(1)}
                  fill={d.fill}
                  opacity={d.op}
                  className={d.pulse ? 'bn' : ''}
                  style={d.pulse ? { animationDelay: `${d.delay}s` } : undefined}
                />
              ))}

              {/* Long-range cross links */}
              {hubData.xlinks.map((l, i) => (
                <path
                  key={`xl-${i}`}
                  d={`M ${l.x0.toFixed(1)} ${l.y0.toFixed(1)} L ${l.x1.toFixed(1)} ${l.y1.toFixed(1)}`}
                  style={{ stroke: 'rgba(233,228,214,0.3)', strokeOpacity: l.op }}
                  strokeWidth="0.85"
                  strokeDasharray="1.5 3"
                  fill="none"
                />
              ))}

              {/* Drifting constellation clusters */}
              {hubData.clusters.map((c, idx) => (
                <g
                  key={`cl-${idx}`}
                  className="drift"
                  style={{
                    animationDuration: `${c.dur}s`,
                    animationDelay: `${c.del}s`,
                  }}
                >
                  {c.edges.map((e, ei) => (
                    <path
                      key={`cle-${ei}`}
                      d={`M ${e.x0.toFixed(1)} ${e.y0.toFixed(1)} L ${e.x1.toFixed(1)} ${e.y1.toFixed(1)}`}
                      style={{ stroke: 'rgba(233,228,214,0.25)' }}
                      strokeWidth="0.85"
                      fill="none"
                    />
                  ))}
                  {c.dots.map((d, di) => (
                    <circle key={`cld-${di}`} cx={d.x.toFixed(1)} cy={d.y.toFixed(1)} r={d.r.toFixed(1)} fill={d.fill} opacity={d.op} />
                  ))}
                </g>
              ))}

              {/* Two dense burst hubs */}
              {[hubData.b1, hubData.b2].map((b, bi) => (
                <g key={`burst-${bi}`}>
                  {b.edges.map((e, ei) => (
                    <path
                      key={`be-${ei}`}
                      d={`M ${e.x0.toFixed(1)} ${e.y0.toFixed(1)} L ${e.x1.toFixed(1)} ${e.y1.toFixed(1)}`}
                      style={{ stroke: 'rgba(233,228,214,0.35)', strokeOpacity: e.op }}
                      strokeWidth="0.85"
                      fill="none"
                    />
                  ))}
                  {b.dots.map((d, di) => (
                    <circle key={`bd-${di}`} cx={d.x.toFixed(1)} cy={d.y.toFixed(1)} r={d.r.toFixed(1)} fill={d.fill} opacity={d.op} />
                  ))}
                </g>
              ))}

              {/* Central connection line */}
              <path d="M -20 -15 L 17 19" style={{ stroke: 'rgba(233,228,214,0.3)', strokeOpacity: 0.2 }} strokeWidth="0.85" fill="none" />

              {/* Copper Core Nucleus */}
              <circle className="nucleus" cx="-20" cy="-15" r="5" style={{ fill: '#C58B5F' }} />
              <circle cx="17" cy="19" r="3.6" fill="#E9E4D6" opacity="0.95" />
            </g>
          </svg>

          {/* Hub Clickable Hotspot */}
          <div
            onClick={() => setSelectedDrawerNode(NODE_ZERO)}
            style={{
              position: 'absolute',
              left: -156,
              top: -156,
              width: 312,
              height: 312,
              borderRadius: '50%',
              cursor: 'pointer',
              zIndex: 20,
            }}
            title="Company Knowledge Base · Node Zero"
          />

          {/* Node Zero Title Below Hub — Sleek Floating Glass Pill */}
          <div
            onClick={() => setSelectedDrawerNode(NODE_ZERO)}
            style={{
              position: 'absolute',
              left: 0,
              top: 146,
              transform: 'translateX(-50%)',
              textAlign: 'center',
              whiteSpace: 'nowrap',
              cursor: 'pointer',
              zIndex: 25,
            }}
          >
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 7,
                padding: '4px 14px',
                borderRadius: 999,
                background: 'rgba(14, 17, 26, 0.88)',
                border: '1px solid rgba(197, 139, 95, 0.35)',
                backdropFilter: 'blur(10px)',
                boxShadow: '0 4px 18px rgba(0,0,0,0.5)',
                transition: 'all 0.2s ease',
              }}
            >
              <span
                style={{
                  width: 6,
                  height: 6,
                  borderRadius: '50%',
                  background: '#C58B5F',
                  boxShadow: '0 0 8px #C58B5F',
                  display: 'inline-block',
                }}
              />
              <span
                style={{
                  fontSize: 9,
                  fontWeight: 800,
                  fontFamily: 'monospace',
                  letterSpacing: '0.22em',
                  color: '#C58B5F',
                }}
              >
                NODE ZERO
              </span>
              <span style={{ fontSize: 9, color: 'rgba(233,228,214,0.25)' }}>·</span>
              <span
                style={{
                  fontSize: 9,
                  fontWeight: 700,
                  letterSpacing: '0.1em',
                  color: '#E9E4D6',
                  textTransform: 'uppercase',
                }}
              >
                SynapseOS Core
              </span>
            </div>
            <div style={{ fontSize: 8, fontWeight: 600, letterSpacing: '0.14em', color: '#686D82', marginTop: 3 }}>
              137 AI AGENTS · P2P MESH
            </div>
          </div>
        </div>

        {/* ── FULL-SCREEN CELESTIAL SPOKES & RADAR INSTRUMENT GRID ── */}
        <svg
          id="spokes"
          viewBox="-3200 -3200 6400 6400"
          width="6400"
          height="6400"
          style={{
            position: 'absolute',
            left: -3200,
            top: -3200,
            overflow: 'visible',
            pointerEvents: 'none',
            display: eFactor <= 0.02 ? 'none' : 'block',
            opacity: Math.max(0, eFactor * 1.4 - 0.2),
            transform: `rotate(${wheelA}deg)`,
            transition: isDraggingRef.current ? 'none' : 'transform 0.42s cubic-bezier(0.2, 0.8, 0.25, 1), opacity 0.4s ease',
            zIndex: 8,
          }}
        >
          {/* Subtle Ambient Radial Grid Glow */}
          <circle r="350" fill="none" stroke="rgba(197, 139, 95, 0.04)" strokeWidth="50" />

          {/* Multiple Concentric Cosmic Orbital Horizon Rings Spanning Across Full Screen */}
          <circle r="120" style={{ stroke: 'rgba(233,228,214,0.06)' }} fill="none" strokeWidth="0.8" strokeDasharray="3 7" />
          <circle r="175" style={{ stroke: 'rgba(233,228,214,0.07)' }} fill="none" strokeWidth="1" strokeDasharray="2 9" />
          {/* Primary Orbit Ring passing through all 7 Department Root Badges (r=240) */}
          <circle r={R_ROOT} style={{ stroke: 'rgba(233,228,214,0.16)' }} fill="none" strokeWidth="1.2" strokeDasharray="4 8" />
          <circle r="380" style={{ stroke: 'rgba(233,228,214,0.07)' }} fill="none" strokeWidth="0.8" strokeDasharray="3 9" />
          <circle r="520" style={{ stroke: 'rgba(233,228,214,0.06)' }} fill="none" strokeWidth="0.8" strokeDasharray="4 14" />
          <circle r="660" style={{ stroke: 'rgba(233,228,214,0.05)' }} fill="none" strokeWidth="0.8" strokeDasharray="3 16" />
          {/* Outer Department Title Orbit Ring (r=730) */}
          <circle r={D_NAME} style={{ stroke: 'rgba(233,228,214,0.09)' }} fill="none" strokeWidth="1" strokeDasharray="3 12" />
          {/* Celestial Horizon Radar Range Rings Extending Across Full Screen */}
          <circle r="920" style={{ stroke: 'rgba(233,228,214,0.05)' }} fill="none" strokeWidth="0.8" strokeDasharray="3 18" />
          <circle r="1200" style={{ stroke: 'rgba(233,228,214,0.045)' }} fill="none" strokeWidth="0.8" strokeDasharray="2 20" />
          <circle r="1600" style={{ stroke: 'rgba(233,228,214,0.04)' }} fill="none" strokeWidth="0.8" strokeDasharray="4 24" />
          <circle r="2100" style={{ stroke: 'rgba(233,228,214,0.035)' }} fill="none" strokeWidth="0.8" strokeDasharray="3 28" />
          <circle r="2700" style={{ stroke: 'rgba(233,228,214,0.03)' }} fill="none" strokeWidth="0.8" strokeDasharray="2 32" />
          <circle r="3200" style={{ stroke: 'rgba(233,228,214,0.025)' }} fill="none" strokeWidth="0.8" strokeDasharray="4 36" />

          {/* 14 Fine Quarter-Step Meridian Compass Guidelines */}
          {Array.from({ length: N_DEPTS * 2 }).map((_, i) => {
            const stepFraction = i % 2 === 0 ? 0.25 : 0.75;
            const deptBase = Math.floor(i / 2);
            const qAngle = ((deptBase + stepFraction) * W_STEP * Math.PI) / 180;
            const qx0 = 420 * Math.sin(qAngle);
            const qy0 = -420 * Math.cos(qAngle);
            const qx1 = 3000 * Math.sin(qAngle);
            const qy1 = -3000 * Math.cos(qAngle);
            return (
              <line
                key={`q-ray-${i}`}
                x1={qx0.toFixed(1)}
                y1={qy0.toFixed(1)}
                x2={qx1.toFixed(1)}
                y2={qy1.toFixed(1)}
                stroke="rgba(233,228,214,0.025)"
                strokeWidth="0.7"
                strokeDasharray="1 18"
              />
            );
          })}

          {/* 7 Intermediate Auxiliary Celestial Compass Rays (Half-Step Angles) */}
          {Array.from({ length: N_DEPTS }).map((_, i) => {
            const midAngle = ((i + 0.5) * W_STEP * Math.PI) / 180;
            const ax0 = 135 * Math.sin(midAngle);
            const ay0 = -135 * Math.cos(midAngle);
            const ax1 = 3100 * Math.sin(midAngle);
            const ay1 = -3100 * Math.cos(midAngle);
            return (
              <g key={`aux-ray-${i}`}>
                <line
                  x1={ax0.toFixed(1)}
                  y1={ay0.toFixed(1)}
                  x2={ax1.toFixed(1)}
                  y2={ay1.toFixed(1)}
                  stroke="rgba(233,228,214,0.04)"
                  strokeWidth="0.8"
                  strokeDasharray="2 12"
                />
                {[720, 1180, 1900, 2600].map((r, ri) => (
                  <circle
                    key={`aux-dot-${ri}`}
                    cx={(r * Math.sin(midAngle)).toFixed(1)}
                    cy={(-r * Math.cos(midAngle)).toFixed(1)}
                    r="1.2"
                    fill="rgba(233,228,214,0.2)"
                  />
                ))}
              </g>
            );
          })}

          {/* 7 Full-Screen Radiant Spoke Axes Connecting Hub to Department & Shooting Outward Across Full Screen */}
          {Array.from({ length: N_DEPTS }).map((_, i) => {
            const dom = TREE_DATA[i];
            const isSpokeHovered = hoveredDept === dom?.name;
            const isAnyHovered = hoveredDept !== null;
            const a = (i * W_STEP * Math.PI) / 180;

            // Inner spoke (Hub to Root Badge): starts at r=95, reaches root badge at r=R_ROOT-32
            const x0 = 95 * Math.sin(a);
            const y0 = -95 * Math.cos(a);
            const x1 = (R_ROOT - 32) * Math.sin(a);
            const y1 = -(R_ROOT - 32) * Math.cos(a);
            const pathD = `M ${x0.toFixed(1)} ${y0.toFixed(1)} L ${x1.toFixed(1)} ${y1.toFixed(1)}`;
            const returnD = `M ${x1.toFixed(1)} ${y1.toFixed(1)} L ${x0.toFixed(1)} ${y0.toFixed(1)}`;

            // Outer extension laser (Extends from outside root badge all the way out across the full screen to r=3100!)
            const ox0 = (R_ROOT + 32) * Math.sin(a);
            const oy0 = -(R_ROOT + 32) * Math.cos(a);
            const ox1 = 3100 * Math.sin(a);
            const oy1 = -3100 * Math.cos(a);

            return (
              <g
                key={`spoke-${i}`}
                onMouseEnter={() => setHoveredDept(dom.name)}
                onMouseLeave={() => setHoveredDept(null)}
                style={{
                  opacity: isSpokeHovered ? 1 : isAnyHovered ? 0.08 : 1,
                  pointerEvents: 'stroke',
                  cursor: 'pointer',
                  transition: 'opacity 0.35s ease',
                }}
              >
                {/* Outer Full-Screen Extension Laser Ray */}
                <line
                  x1={ox0.toFixed(1)}
                  y1={oy0.toFixed(1)}
                  x2={ox1.toFixed(1)}
                  y2={oy1.toFixed(1)}
                  stroke={isSpokeHovered ? dom.color : 'rgba(233,228,214,0.1)'}
                  strokeWidth={isSpokeHovered ? 2.2 : 1}
                  strokeDasharray={isSpokeHovered ? 'none' : '3 9'}
                  style={{
                    filter: isSpokeHovered ? `drop-shadow(0 0 10px ${dom.color})` : 'none',
                    transition: 'all 0.3s ease',
                  }}
                />

                {/* Outer Terminal Horizon Radar Node at r=3100 */}
                <circle
                  cx={ox1.toFixed(1)}
                  cy={oy1.toFixed(1)}
                  r={isSpokeHovered ? 3.5 : 2}
                  fill={isSpokeHovered ? dom.color : 'rgba(233,228,214,0.35)'}
                />

                {/* Primary Spoke Line (Hub to Root Badge) */}
                <path
                  d={pathD}
                  style={{
                    stroke: isSpokeHovered ? dom.color : 'rgba(233,228,214,0.22)',
                    filter: isSpokeHovered ? `drop-shadow(0 0 8px ${dom.color})` : 'none',
                    transition: 'stroke 0.3s ease, filter 0.3s ease',
                  }}
                  strokeWidth={isSpokeHovered ? 2.8 : 1.6}
                  strokeDasharray={isSpokeHovered ? 'none' : '3 7'}
                  fill="none"
                />

                {/* Instrument Junction Nodes Along Spoke Axis */}
                {[225, 350, 480, 570, 720, 920, 1180, 1500, 1900, 2400, 2900].map((r, ri) => (
                  <circle
                    key={`junc-${ri}`}
                    cx={(r * Math.sin(a)).toFixed(1)}
                    cy={(-r * Math.cos(a)).toFixed(1)}
                    r={isSpokeHovered ? (r === 350 ? 3.5 : 2.8) : (r === 350 ? 2.2 : 1.5)}
                    style={{
                      fill: isSpokeHovered ? dom.color : 'rgba(233,228,214,0.35)',
                      transition: 'all 0.3s ease',
                    }}
                  />
                ))}

                {/* Futuristic HUD Coordinate Tag at r=920 */}
                <g
                  transform={`translate(${(920 * Math.sin(a)).toFixed(1)}, ${(-920 * Math.cos(a)).toFixed(1)}) rotate(${((a * 180) / Math.PI + 90).toFixed(1)})`}
                  opacity={isSpokeHovered ? 0.95 : 0.42}
                  style={{ transition: 'opacity 0.3s ease' }}
                >
                  <text
                    x="0"
                    y="-5"
                    textAnchor="middle"
                    fill={isSpokeHovered ? dom.color : 'rgba(233,228,214,0.6)'}
                    fontSize="7"
                    fontFamily="monospace"
                    fontWeight="700"
                    letterSpacing="0.16em"
                  >
                    {`SEC-0${i + 1} · ${(i * W_STEP).toFixed(1)}°`}
                  </text>
                </g>

                {/* Fast Outward Streaming Energy Particle */}
                <circle
                  r={isSpokeHovered ? 3.8 : 2.5}
                  style={{ fill: isSpokeHovered ? '#FFFFFF' : '#C58B5F' }}
                  opacity={isSpokeHovered ? 1 : 0.9}
                >
                  <animateMotion
                    dur={`${(2.2 + (i % 3) * 0.5).toFixed(1)}s`}
                    begin={`${(i * 0.35).toFixed(2)}s`}
                    repeatCount="indefinite"
                    path={pathD}
                  />
                </circle>

                {/* Inward Echo Particle */}
                <circle
                  r={isSpokeHovered ? 2.8 : 1.8}
                  style={{ fill: isSpokeHovered ? dom.color : '#E9E4D6' }}
                  opacity={isSpokeHovered ? 1 : 0.65}
                >
                  <animateMotion
                    dur={`${(3.2 + (i % 2) * 0.7).toFixed(1)}s`}
                    begin={`${(i * 0.48 + 1.1).toFixed(2)}s`}
                    repeatCount="indefinite"
                    path={returnD}
                  />
                </circle>
              </g>
            );
          })}
        </svg>

        {/* ── 7 DEPARTMENTS: DYNAMIC POSITION & ROTATION ── */}
        {computedDepts.map((dMeta, di) => {
          // Dynamic calculation based on wheelA & eFactor:
          // In radial wheel mode (e=1):
          const degRadial = wheelA + di * W_STEP;
          const aRadial = (degRadial * Math.PI) / 180;
          const xRadial = R_ROOT * Math.sin(aRadial);
          const yRadial = -R_ROOT * Math.cos(aRadial);
          const rotRadial = degRadial;

          // Department name position (sits at radius 475px):
          const wnXRadial = D_NAME * Math.sin(aRadial);
          const wnYRadial = -D_NAME * Math.cos(aRadial);

          // In row mode (e=0):
          // Seamlessly cycle departments around the center so active department is at x=0 (dead center)
          const lineOffsetIndex = (180 - wheelA) / W_STEP;
          const rawDiff = di - lineOffsetIndex;
          let wrappedDiff = ((rawDiff % N_DEPTS) + N_DEPTS) % N_DEPTS;
          if (wrappedDiff > N_DEPTS / 2) wrappedDiff -= N_DEPTS;
          const xLine = wrappedDiff * LINE_PITCH;
          const yLine = 0;
          const rotLine = 0;
          const wnXLine = 0;
          const wnYLine = 135;

          // Interpolated coordinates (caterpillar unroll):
          const curX = (1 - eFactor) * xLine + eFactor * xRadial;
          const curY = (1 - eFactor) * yLine + eFactor * yRadial;
          const curRot = (1 - eFactor) * rotLine + eFactor * rotRadial;

          const curWnX = (1 - eFactor) * wnXLine + eFactor * wnXRadial;
          const curWnY = (1 - eFactor) * wnYLine + eFactor * wnYRadial;

          const isFocused = di === focusedIdx;
          const isHovered = hoveredDept === dMeta.dept.name;
          const isAnyHovered = hoveredDept !== null;
          const iconSvg = ICONS[DOM_ICONS[dMeta.dept.name] || 'sparkle'];

          // Department opacity:
          // When any department is hovered: hovered one is bright (1.0), all others fade to 0.16
          let deptOpacity = 1;
          if (isAnyHovered) {
            deptOpacity = isHovered ? 1.0 : 0.16;
          } else {
            deptOpacity = introBloomed ? (eFactor < 0.5 && !isFocused ? 0.35 : 1.0) : 0;
          }

          return (
            <div
              key={dMeta.dept.name}
              onClick={(ev) => {
                if (totalDragDistRef.current > 12) return;
                if (!isFocused) {
                  setWheelA(180 - di * W_STEP);
                }
              }}
              onMouseEnter={() => setHoveredDept(dMeta.dept.name)}
              onMouseLeave={() => setHoveredDept(null)}
              style={{
                position: 'absolute',
                left: 0,
                top: 0,
                transform: `translate3d(${curX.toFixed(1)}px, ${curY.toFixed(1)}px, 0px)`,
                willChange: isDraggingRef.current ? 'transform' : 'auto',
                opacity: deptOpacity,
                filter: isHovered
                  ? `drop-shadow(0 0 24px ${dMeta.dept.color}aa) brightness(1.22)`
                  : 'none',
                transition: isDraggingRef.current
                  ? 'none'
                  : 'transform 0.42s cubic-bezier(0.2, 0.8, 0.25, 1), opacity 0.3s ease, filter 0.3s ease',
                zIndex: isHovered ? 60 : isFocused ? 25 : 15,
                pointerEvents: 'auto',
                cursor: 'pointer',
              }}
            >
              {/* Rotation wrapper that points along the tangent / radial angle */}
              <div
                style={{
                  position: 'absolute',
                  left: 0,
                  top: 0,
                  transform: `rotate(${curRot.toFixed(2)}deg) ${isHovered ? 'scale(1.06)' : 'scale(1)'}`,
                  transition: isDraggingRef.current ? 'none' : 'transform 0.42s cubic-bezier(0.2, 0.8, 0.25, 1)',
                }}
              >
                {/* Scaler & Dendritic Tree Lines */}
                <div
                  style={{
                    position: 'absolute',
                    left: 0,
                    top: 0,
                    transform: isHovered ? 'scale(1.08)' : isFocused ? 'scale(1.05)' : 'scale(1)',
                    transition: 'transform 0.3s ease',
                  }}
                >
                  <svg
                    viewBox="-400 -520 800 640"
                    width="800"
                    height="640"
                    style={{
                      position: 'absolute',
                      left: -400,
                      top: -520,
                      overflow: 'visible',
                      pointerEvents: 'none',
                    }}
                  >
                    {dMeta.paths.map((p, pi) => (
                      <path
                        key={`line-${pi}`}
                        d={`M ${p.x0.toFixed(1)} ${p.y0.toFixed(1)} L ${p.x1.toFixed(1)} ${p.y1.toFixed(1)}`}
                        style={{
                          stroke: isHovered ? dMeta.dept.color : 'rgba(233,228,214,0.34)',
                          strokeOpacity: isHovered ? Math.min(1, p.op * 2.2 + 0.35) : p.op,
                          transition: 'stroke 0.25s ease, stroke-opacity 0.25s ease',
                        }}
                        strokeWidth={isHovered ? 2.6 : 1.8}
                        strokeLinecap="round"
                        fill="none"
                      />
                    ))}

                    {/* Function branch colored hubs */}
                    {dMeta.branches.map((b, bi) => (
                      <circle
                        key={`fn-hub-${bi}`}
                        cx={b.ex.toFixed(1)}
                        cy={b.ey.toFixed(1)}
                        r={isHovered ? 6 : 4.8}
                        fill={dMeta.dept.color}
                        style={{
                          transition: 'r 0.2s ease',
                        }}
                      />
                    ))}
                  </svg>

                  {/* Circular White Node Dots (.jdot) */}
                  {dMeta.branches.flatMap((b) =>
                    b.jobs.map((node) => {
                      const isHovered = hoveredNode === node.job.name;
                      return (
                        <div
                          key={node.job.name}
                          onClick={(ev) => {
                            ev.stopPropagation();
                            openJobInDrawer(node.job, node.deptName, node.deptColor);
                          }}
                          onMouseEnter={() => setHoveredNode(node.job.name)}
                          onMouseLeave={() => setHoveredNode(null)}
                          className="tree-node-interactive"
                          title={`${node.job.name} (${node.level})`}
                          style={{
                            position: 'absolute',
                            left: `${node.x.toFixed(1)}px`,
                            top: `${node.y.toFixed(1)}px`,
                            width: 15,
                            height: 15,
                            margin: '-7.5px 0 0 -7.5px',
                            borderRadius: '50%',
                            background: node.level === 'autonomous' ? '#E9E4D6' : 'rgba(233,228,214,0.1)',
                            border:
                              node.level === 'autonomous'
                                ? 'none'
                                : `1.5px solid ${
                                    node.level === 'assisted' ? 'rgba(233,228,214,0.65)' : 'rgba(233,228,214,0.2)'
                                  }`,
                            boxShadow:
                              node.level === 'autonomous'
                                ? isHovered
                                  ? `0 0 16px ${node.deptColor}, 0 0 24px #fff`
                                  : '0 0 8px rgba(233,228,214,0.4)'
                                : 'none',
                            cursor: 'pointer',
                            zIndex: 30,
                          }}
                        >
                          {/* Hover Tooltip label */}
                          {isHovered && (
                            <div
                              style={{
                                position: 'absolute',
                                left: '50%',
                                bottom: 20,
                                transform: 'translateX(-50%)',
                                whiteSpace: 'nowrap',
                                fontSize: 11,
                                fontWeight: 700,
                                color: '#FFFFFF',
                                background: 'rgba(14,17,24,0.92)',
                                border: `1px solid ${node.deptColor}`,
                                borderRadius: 6,
                                padding: '3px 8px',
                                pointerEvents: 'none',
                                zIndex: 100,
                                boxShadow: '0 4px 14px rgba(0,0,0,0.6)',
                              }}
                            >
                              {node.job.name}
                            </div>
                          )}
                        </div>
                      );
                    })
                  )}

                  {/* Root Department Glyph Badge (.rootb) */}
                  <div
                    onClick={(ev) => {
                      ev.stopPropagation();
                      setWheelA(180 - di * W_STEP);
                      handleOpenDept(dMeta.dept);
                    }}
                    className="rootb-glow"
                    style={{
                      position: 'absolute',
                      left: 0,
                      top: 0,
                      width: 64,
                      height: 64,
                      margin: '-32px 0 0 -32px',
                      borderRadius: '50%',
                      display: 'grid',
                      placeItems: 'center',
                      background: isHovered ? `${dMeta.dept.color}24` : 'rgba(233,228,214,0.06)',
                      border: `${isHovered ? 2.2 : 1.5}px solid ${dMeta.dept.color}`,
                      boxShadow: isHovered
                        ? `0 0 0 8px ${dMeta.dept.color}35, 0 0 35px ${dMeta.dept.color}88, 0 0 60px ${dMeta.dept.color}55`
                        : `0 0 0 6px ${dMeta.dept.color}22, 0 0 24px ${dMeta.dept.color}33`,
                      transform: isHovered ? 'scale(1.15)' : 'scale(1)',
                      cursor: 'pointer',
                      zIndex: 32,
                      transition: 'all 0.25s ease',
                    }}
                  >
                    <svg
                      viewBox="0 0 24 24"
                      width="27"
                      height="27"
                      fill="none"
                      stroke={dMeta.dept.color}
                      strokeWidth="1.7"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      style={{
                        transform: `rotate(${(-curRot).toFixed(2)}deg)`,
                        transition: isDraggingRef.current ? 'none' : 'transform 0.08s linear',
                      }}
                      dangerouslySetInnerHTML={{ __html: iconSvg }}
                    />
                  </div>
                </div>
              </div>

              {/* Department Name & Subtitle (.wname) — Positioned Outside the Nodes Area */}
              <div
                onClick={(ev) => {
                  ev.stopPropagation();
                  setWheelA(180 - di * W_STEP);
                  handleOpenDept(dMeta.dept);
                }}
                onMouseEnter={() => setHoveredDept(dMeta.dept.name)}
                onMouseLeave={() => setHoveredDept(null)}
                style={{
                  position: 'absolute',
                  left: eFactor > 0.5 ? `${(wnXRadial - xRadial).toFixed(1)}px` : '0px',
                  top: eFactor > 0.5 ? `${(wnYRadial - yRadial).toFixed(1)}px` : '62px',
                  transform: isHovered ? 'translate(-50%, -50%) scale(1.08)' : 'translate(-50%, -50%) scale(1)',
                  textAlign: 'center',
                  cursor: 'pointer',
                  zIndex: isHovered ? 75 : 40,
                  whiteSpace: 'nowrap',
                  transition: isDraggingRef.current ? 'none' : 'all 0.25s cubic-bezier(0.2, 0.8, 0.25, 1)',
                }}
              >
                {/* Floating Glass HUD Pill — Crystal Clear & Zero Collision with Nodes */}
                <div
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 8,
                    padding: '6px 18px',
                    borderRadius: 999,
                    background: isHovered ? 'rgba(15, 20, 32, 0.94)' : 'rgba(12, 16, 26, 0.88)',
                    border: isHovered
                      ? `1.5px solid ${dMeta.dept.color}`
                      : isFocused
                      ? `1px solid ${dMeta.dept.color}88`
                      : '1px solid rgba(233, 228, 214, 0.2)',
                    backdropFilter: 'blur(12px)',
                    boxShadow: isHovered
                      ? `0 0 24px ${dMeta.dept.color}66, 0 4px 18px rgba(0,0,0,0.6)`
                      : '0 4px 16px rgba(0,0,0,0.45)',
                    transition: 'all 0.25s ease',
                  }}
                >
                  <span
                    style={{
                      width: 7,
                      height: 7,
                      borderRadius: '50%',
                      background: dMeta.dept.color,
                      boxShadow: `0 0 8px ${dMeta.dept.color}`,
                      display: 'inline-block',
                      flexShrink: 0,
                    }}
                  />
                  <span
                    style={{
                      fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
                      fontSize: 14,
                      fontWeight: 800,
                      letterSpacing: isHovered ? '0.22em' : '0.18em',
                      color: isHovered || isFocused ? '#FFFFFF' : '#E9E4D6',
                      textTransform: 'uppercase',
                      textShadow: isHovered ? `0 0 16px ${dMeta.dept.color}` : 'none',
                      transition: 'all 0.25s ease',
                    }}
                  >
                    {dMeta.dept.name}
                  </span>
                </div>
                <div
                  style={{
                    fontSize: 9.5,
                    fontWeight: 600,
                    letterSpacing: '0.12em',
                    color: isHovered ? dMeta.dept.color : isFocused ? '#CAD4FF' : '#7E8398',
                    marginTop: 4,
                    transition: 'color 0.25s ease',
                  }}
                >
                  {dMeta.dept.sub}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* ── ZOOMED DEPARTMENT NETWORK STAGE (Exact Match to User Reference Screenshot) ── */}
      {openedDept && bloomGeometry && (
        <div
          id="zoomed-department-stage"
          onPointerDown={(e) => {
            if ((e.target as HTMLElement).closest('button')) return;
            isPanningDeptRef.current = true;
            deptPanStartRef.current = { x: e.clientX, y: e.clientY };
            deptInitialPanRef.current = { ...deptPan };
          }}
          onPointerMove={(e) => {
            if (!isPanningDeptRef.current) return;
            const dx = e.clientX - deptPanStartRef.current.x;
            const dy = e.clientY - deptPanStartRef.current.y;
            setDeptPan({
              x: deptInitialPanRef.current.x + dx,
              y: deptInitialPanRef.current.y + dy,
            });
          }}
          onPointerUp={() => {
            isPanningDeptRef.current = false;
          }}
          onPointerLeave={() => {
            isPanningDeptRef.current = false;
          }}
          onWheel={(e) => {
            e.stopPropagation();
            const delta = e.deltaY;
            setDeptZoom((prev) => Math.min(1.8, Math.max(0.65, prev - delta * 0.0015)));
          }}
          style={{
            position: 'fixed',
            inset: 0,
            zIndex: 45,
            overflow: 'hidden',
            cursor: isPanningDeptRef.current ? 'grabbing' : 'grab',
            touchAction: 'none',
          }}
        >
          {/* 1. Giant Watermark Serif Text in Background (e.g. "SALES") */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '46%',
              transform: `translate(calc(-50% + ${deptPan.x * 0.25}px), calc(-50% + ${deptPan.y * 0.25}px)) scale(${bloomActive ? 1 : 0.85})`,
              fontFamily: "'Cinzel', 'Playfair Display', 'Times New Roman', Georgia, serif",
              fontSize: Math.min(windowSize.width * 0.28, 300),
              fontWeight: 400,
              letterSpacing: '0.24em',
              color: openedDept.color,
              opacity: bloomActive ? 0.08 : 0,
              transition: isPanningDeptRef.current ? 'none' : 'opacity 0.75s ease, transform 0.85s cubic-bezier(0.16, 1, 0.3, 1)',
              userSelect: 'none',
              pointerEvents: 'none',
              whiteSpace: 'nowrap',
              textTransform: 'uppercase',
              zIndex: 1,
            }}
          >
            {openedDept.name}
          </div>

          {/* 2. Camera-Zoomed Transform Stage Container */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '50%',
              transform: `translate(calc(-50% + ${deptPan.x}px), calc(-50% + ${deptPan.y}px)) scale(${bloomActive ? deptZoom : 0.25})`,
              transformOrigin: '50% 50%',
              transition: isPanningDeptRef.current
                ? 'none'
                : 'transform 0.75s cubic-bezier(0.16, 1, 0.3, 1), opacity 0.5s ease',
              opacity: bloomActive ? 1 : 0,
              pointerEvents: 'auto',
              width: 0,
              height: 0,
              zIndex: 5,
            }}
          >
            {/* Background Celestial Orbit Lines and Coordinate Grid */}
            <svg
              viewBox="-900 -650 1800 1200"
              width="1800"
              height="1200"
              style={{
                position: 'absolute',
                left: -900,
                top: -650,
                pointerEvents: 'none',
                overflow: 'visible',
              }}
            >
              {/* Concentric Horizon Arcs passing through the nodes */}
              <circle cx="0" cy="0" r="280" fill="none" stroke="rgba(233, 228, 214, 0.07)" strokeWidth="1" strokeDasharray="4 12" />
              <circle cx="0" cy="0" r="460" fill="none" stroke="rgba(233, 228, 214, 0.05)" strokeWidth="1" strokeDasharray="3 14" />
              <circle cx="0" cy="0" r="680" fill="none" stroke="rgba(233, 228, 214, 0.04)" strokeWidth="1" strokeDasharray="2 18" />

              {/* 3. Connecting Network Lines (Intra-branch and Lateral Cross Links) */}
              {bloomGeometry.links.map((link) => (
                <g key={link.id}>
                  {/* Outer soft glow line */}
                  <line
                    x1={link.x0}
                    y1={link.y0}
                    x2={link.x1}
                    y2={link.y1}
                    stroke={openedDept.color}
                    strokeWidth={link.isCross ? 1.8 : 2.6}
                    strokeOpacity={bloomActive ? (link.isCross ? 0.35 : 0.45) : 0}
                    strokeDasharray={link.isCross ? '4 4' : 'none'}
                    strokeLinecap="round"
                    style={{
                      transition: 'stroke-opacity 0.6s ease',
                      filter: `drop-shadow(0 0 8px ${openedDept.color})`,
                    }}
                  />
                  {/* Foreground crisp white/ivory line */}
                  <line
                    x1={link.x0}
                    y1={link.y0}
                    x2={link.x1}
                    y2={link.y1}
                    stroke="#E9E4D6"
                    strokeWidth={link.isCross ? 1.4 : 1.9}
                    strokeOpacity={bloomActive ? (link.isCross ? 0.6 : 0.85) : 0}
                    strokeDasharray={link.isCross ? '4 4' : 'none'}
                    strokeLinecap="round"
                    style={{
                      transition: 'stroke-opacity 0.6s ease',
                    }}
                  />
                </g>
              ))}

              {/* Lateral Pin Stems to Coral Dots */}
              {bloomGeometry.branches.flatMap((b) =>
                b.nodes.map((n) => (
                  <line
                    key={`pin-stem-${n.job.name}`}
                    x1={n.targetX}
                    y1={n.targetY}
                    x2={n.targetX + 24}
                    y2={n.targetY - 20}
                    stroke="rgba(255, 138, 122, 0.75)"
                    strokeWidth="1.4"
                    strokeOpacity={bloomActive ? 0.85 : 0}
                    style={{
                      transition: `opacity 0.6s ease ${(0.2 + n.bi * 0.07 + n.ji * 0.05).toFixed(2)}s`,
                    }}
                  />
                ))
              )}
            </svg>

            {/* 4. Function Category Titles at Apex of Each Branch */}
            {bloomGeometry.branches.map((b, bi) => (
              <div
                key={`cat-head-${b.fn.name}`}
                style={{
                  position: 'absolute',
                  left: 0,
                  top: 0,
                  transform: bloomActive
                    ? `translate(${b.catX}px, ${b.catY}px) translate(-50%, -100%) scale(1)`
                    : `translate(0px, 0px) translate(-50%, -50%) scale(0.2)`,
                  opacity: bloomActive ? 1 : 0,
                  transition: `transform 0.85s cubic-bezier(0.16, 1, 0.3, 1) ${(0.3 + bi * 0.06).toFixed(2)}s, opacity 0.5s ease ${(0.3 + bi * 0.06).toFixed(2)}s`,
                  textAlign: 'center',
                  pointerEvents: 'none',
                  whiteSpace: 'nowrap',
                }}
              >
                <div
                  style={{
                    fontFamily: "'Plus Jakarta Sans', system-ui, sans-serif",
                    fontSize: 11,
                    fontWeight: 800,
                    letterSpacing: '0.18em',
                    color: '#FFFFFF',
                    textTransform: 'uppercase',
                    textShadow: '0 2px 10px rgba(0,0,0,0.95), 0 0 16px rgba(0,0,0,0.85)',
                  }}
                >
                  {b.fn.name}
                </div>
                <div
                  style={{
                    fontFamily: 'monospace',
                    fontSize: 9,
                    fontWeight: 700,
                    letterSpacing: '0.14em',
                    color: openedDept.color,
                    marginTop: 2,
                    textTransform: 'uppercase',
                    textShadow: '0 1px 6px rgba(0,0,0,0.85)',
                  }}
                >
                  {b.fn.jobs.length} JOBS
                </div>
              </div>
            ))}

            {/* 5. Start Node / Queen Manager Anchor (START HERE) */}
            <div
              style={{
                position: 'absolute',
                left: 0,
                top: 0,
                transform: `translate(${bloomGeometry.startNode.x}px, ${bloomGeometry.startNode.y}px)`,
                zIndex: 40,
              }}
            >
              {/* START HERE Badge */}
              <div
                style={{
                  position: 'absolute',
                  top: -24,
                  left: '50%',
                  transform: 'translateX(-50%)',
                  whiteSpace: 'nowrap',
                  textAlign: 'center',
                  pointerEvents: 'none',
                }}
              >
                <span
                  style={{
                    fontFamily: 'monospace',
                    fontSize: 8.5,
                    fontWeight: 800,
                    letterSpacing: '0.18em',
                    color: '#FF8A7A',
                    textShadow: '0 0 10px rgba(255,138,122,0.9), 0 1px 4px rgba(0,0,0,0.95)',
                    textTransform: 'uppercase',
                  }}
                >
                  START HERE
                </span>
              </div>

              {/* Start Node Button */}
              <button
                onClick={handleCloseDept}
                title="Department Root · Click to return to 360° orbit"
                style={{
                  position: 'absolute',
                  left: 0,
                  top: 0,
                  width: 54,
                  height: 54,
                  transform: 'translate(-50%, -50%)',
                  borderRadius: '50%',
                  background: 'rgba(12, 16, 26, 0.95)',
                  border: `2.5px solid ${openedDept.color}`,
                  boxShadow: `0 0 24px ${openedDept.color}88, 0 4px 18px rgba(0,0,0,0.6)`,
                  display: 'grid',
                  placeItems: 'center',
                  cursor: 'pointer',
                  padding: 0,
                  transition: 'all 0.22s ease',
                }}
              >
                <svg
                  viewBox="0 0 24 24"
                  width="22"
                  height="22"
                  fill="none"
                  stroke={openedDept.color}
                  strokeWidth="2.1"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  dangerouslySetInnerHTML={{ __html: ICONS['target'] || ICONS['sparkle'] }}
                />
              </button>

              {/* Label underneath Start Node */}
              <div
                style={{
                  position: 'absolute',
                  left: 0,
                  top: 32,
                  transform: 'translateX(-50%)',
                  textAlign: 'center',
                  whiteSpace: 'nowrap',
                  pointerEvents: 'none',
                }}
              >
                <span
                  style={{
                    fontSize: 11,
                    fontWeight: 700,
                    letterSpacing: '0.04em',
                    color: '#FFFFFF',
                    textShadow: '0 1px 4px rgba(0,0,0,0.95)',
                  }}
                >
                  {openedDept.name} Mesh Core
                </span>
              </div>
            </div>

            {/* 6. All Blooming Job Nodes (54px Diameter White Circular Buttons) */}
            {bloomGeometry.branches.flatMap((b) =>
              b.nodes.map((n) => {
                const isNodeHovered = hoveredNode === n.job.name;
                const iconKey = getJobIcon(n.job.name, n.ji + b.bi * 5);
                const iconPath = ICONS[iconKey] || ICONS['sparkle'];
                const delay = (0.08 + n.bi * 0.07 + n.ji * 0.05).toFixed(2);

                return (
                  <div
                    key={`node-${n.job.name}`}
                    style={{
                      position: 'absolute',
                      left: 0,
                      top: 0,
                      transform: `translate(${n.targetX}px, ${n.targetY}px)`,
                      zIndex: isNodeHovered ? 60 : n.isManager ? 45 : 30,
                    }}
                  >
                    {/* Portal Ripple Wave Ring Animation */}
                    {bloomActive && (
                      <div
                        className="portal-ripple"
                        style={{
                          animationDelay: `${delay}s`,
                          borderColor: n.isManager ? openedDept.color : 'rgba(255, 255, 255, 0.7)',
                        }}
                      />
                    )}

                    {/* Lateral Pink/Coral Pin Dot on 24px Stalk (matching user reference screenshot) */}
                    <div
                      style={{
                        position: 'absolute',
                        left: 24,
                        top: -20,
                        width: 6,
                        height: 6,
                        borderRadius: '50%',
                        background: '#FF8A7A',
                        boxShadow: '0 0 8px #FF8A7A, 0 0 14px rgba(255,138,122,0.8)',
                        transform: 'translate(-50%, -50%)',
                        pointerEvents: 'none',
                        zIndex: 35,
                      }}
                    />

                    {/* Manager Double Concentric Rings (matching Web & Maps Scraping in screenshot) */}
                    {n.isManager && (
                      <>
                        {/* Manager Title Badge Above Node */}
                        <div
                          style={{
                            position: 'absolute',
                            top: -26,
                            left: '50%',
                            transform: 'translateX(-50%)',
                            whiteSpace: 'nowrap',
                            textAlign: 'center',
                            pointerEvents: 'none',
                            zIndex: 40,
                          }}
                        >
                          <span
                            style={{
                              fontSize: 10.5,
                              fontWeight: 700,
                              letterSpacing: '0.02em',
                              color: '#FFFFFF',
                              textShadow: '0 1px 4px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9)',
                            }}
                          >
                            {n.managerTitle}
                          </span>
                        </div>

                        {/* Outer Concentric Ring */}
                        <div
                          style={{
                            position: 'absolute',
                            left: -41,
                            top: -41,
                            width: 82,
                            height: 82,
                            borderRadius: '50%',
                            border: '1.2px solid rgba(233, 228, 214, 0.5)',
                            pointerEvents: 'none',
                            boxShadow: `0 0 16px ${openedDept.color}33`,
                          }}
                        />
                        {/* Inner Concentric Ring */}
                        <div
                          style={{
                            position: 'absolute',
                            left: -34,
                            top: -34,
                            width: 68,
                            height: 68,
                            borderRadius: '50%',
                            border: '1.5px solid rgba(233, 228, 214, 0.85)',
                            pointerEvents: 'none',
                          }}
                        />
                      </>
                    )}

                    {/* White Circular Node Button (54px Diameter matching screenshot) */}
                    <button
                      onClick={(ev) => {
                        ev.stopPropagation();
                        openJobInDrawer(n.job, openedDept.name, openedDept.color);
                      }}
                      onMouseEnter={() => setHoveredNode(n.job.name)}
                      onMouseLeave={() => setHoveredNode(null)}
                      style={{
                        position: 'absolute',
                        left: 0,
                        top: 0,
                        width: 54,
                        height: 54,
                        margin: '-27px 0 0 -27px',
                        borderRadius: '50%',
                        background: '#FFFFFF',
                        border: isNodeHovered
                          ? `2.8px solid ${openedDept.color}`
                          : '2.2px solid rgba(233, 228, 214, 0.95)',
                        boxShadow: isNodeHovered
                          ? `0 0 26px ${openedDept.color}, 0 0 45px #ffffff, 0 6px 18px rgba(0,0,0,0.6)`
                          : '0 4px 18px rgba(0,0,0,0.5), 0 0 16px rgba(255,255,255,0.45)',
                        display: 'grid',
                        placeItems: 'center',
                        cursor: 'pointer',
                        padding: 0,
                        transform: isNodeHovered ? 'scale(1.18)' : 'scale(1)',
                        transition: 'all 0.22s cubic-bezier(0.2, 0.8, 0.25, 1)',
                        animation: bloomActive
                          ? `portalBloom 0.65s cubic-bezier(0.34, 1.56, 0.64, 1) ${delay}s both`
                          : 'none',
                        zIndex: 32,
                      }}
                      title={`${n.job.name} · Click into and use`}
                    >
                      <svg
                        viewBox="0 0 24 24"
                        width="22"
                        height="22"
                        fill="none"
                        stroke="#121622"
                        strokeWidth="2.1"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        dangerouslySetInnerHTML={{ __html: iconPath }}
                      />
                    </button>

                    {/* Job Title Label Underneath */}
                    <div
                      style={{
                        position: 'absolute',
                        left: 0,
                        top: 32,
                        transform: 'translateX(-50%)',
                        textAlign: 'center',
                        whiteSpace: 'nowrap',
                        pointerEvents: 'none',
                        zIndex: 35,
                      }}
                    >
                      <span
                        style={{
                          fontSize: 11.5,
                          fontWeight: 700,
                          letterSpacing: '0.02em',
                          color: isNodeHovered ? '#FFFFFF' : '#FFFFFF',
                          textShadow: '0 1px 4px rgba(0,0,0,0.95), 0 2px 10px rgba(0,0,0,0.9)',
                          transition: 'color 0.2s ease',
                        }}
                      >
                        {n.job.name}
                      </span>
                    </div>
                  </div>
                );
              })
            )}
          </div>

          {/* 7. Subtle Zoom & Navigation HUD Controls (Bottom-Right) */}
          <div
            style={{
              position: 'fixed',
              bottom: 24,
              right: 24,
              display: 'flex',
              alignItems: 'center',
              gap: 8,
              zIndex: 85,
              background: 'rgba(12, 16, 26, 0.88)',
              border: '1px solid rgba(233, 228, 214, 0.2)',
              borderRadius: 999,
              padding: '4px 10px',
              backdropFilter: 'blur(10px)',
              boxShadow: '0 4px 18px rgba(0,0,0,0.5)',
            }}
          >
            <button
              onClick={() => setDeptZoom((prev) => Math.min(1.8, prev + 0.15))}
              title="Zoom In"
              style={{
                width: 28,
                height: 28,
                display: 'grid',
                placeItems: 'center',
                background: 'transparent',
                border: 'none',
                color: '#E9E4D6',
                fontSize: 14,
                cursor: 'pointer',
              }}
            >
              +
            </button>
            <button
              onClick={() => setDeptZoom((prev) => Math.max(0.65, prev - 0.15))}
              title="Zoom Out"
              style={{
                width: 28,
                height: 28,
                display: 'grid',
                placeItems: 'center',
                background: 'transparent',
                border: 'none',
                color: '#E9E4D6',
                fontSize: 14,
                cursor: 'pointer',
              }}
            >
              -
            </button>
            <div style={{ width: 1, height: 16, background: 'rgba(233, 228, 214, 0.2)' }} />
            <button
              onClick={() => {
                setDeptPan({ x: 0, y: 0 });
                setDeptZoom(1.0);
              }}
              title="Reset View"
              style={{
                background: 'transparent',
                border: 'none',
                color: '#C58B5F',
                fontSize: 10,
                fontFamily: 'monospace',
                fontWeight: 700,
                cursor: 'pointer',
                padding: '0 4px',
              }}
            >
              RESET
            </button>
          </div>
        </div>
      )}

      {/* ── BOTTOM NAVIGATION CHEVRONS (< and >) ── */}
      <div
        style={{
          position: 'fixed',
          bottom: eFactor > 0.5 ? '2.5%' : '3.8%',
          left: 0,
          right: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: Math.max(160, Math.round(440 * responsiveScale)),
          pointerEvents: 'none',
          zIndex: 80,
          transition: 'gap 0.3s ease, bottom 0.3s ease',
        }}
      >
        <button
          onClick={openedDept ? () => stepOpenedDept(-1) : stepPrev}
          title={openedDept ? "Previous Department (or Left Arrow)" : "Previous Department (or Left Arrow)"}
          style={{
            pointerEvents: 'auto',
            width: 44,
            height: 44,
            display: 'grid',
            placeItems: 'center',
            background: 'rgba(14,17,24,0.78)',
            border: '1px solid rgba(233,228,214,0.22)',
            borderRadius: '50%',
            color: '#B9B4A6',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
            backdropFilter: 'blur(8px)',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.color = '#FFFFFF';
            e.currentTarget.style.borderColor = openedDept ? openedDept.color : '#C58B5F';
            e.currentTarget.style.transform = 'scale(1.08)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.color = '#B9B4A6';
            e.currentTarget.style.borderColor = 'rgba(233,228,214,0.22)';
            e.currentTarget.style.transform = 'scale(1)';
          }}
        >
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="15 18 9 12 15 6" />
          </svg>
        </button>

        <button
          onClick={openedDept ? () => stepOpenedDept(1) : stepNext}
          title={openedDept ? "Next Department (or Right Arrow)" : "Next Department (or Right Arrow)"}
          style={{
            pointerEvents: 'auto',
            width: 44,
            height: 44,
            display: 'grid',
            placeItems: 'center',
            background: 'rgba(14,17,24,0.78)',
            border: '1px solid rgba(233,228,214,0.22)',
            borderRadius: '50%',
            color: '#B9B4A6',
            cursor: 'pointer',
            transition: 'all 0.2s ease',
            backdropFilter: 'blur(8px)',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.color = '#FFFFFF';
            e.currentTarget.style.borderColor = openedDept ? openedDept.color : '#C58B5F';
            e.currentTarget.style.transform = 'scale(1.08)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.color = '#B9B4A6';
            e.currentTarget.style.borderColor = 'rgba(233,228,214,0.22)';
            e.currentTarget.style.transform = 'scale(1)';
          }}
        >
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="9 18 15 12 9 6" />
          </svg>
        </button>
      </div>

      {/* ── RESPONSIVE SCREEN-FIT ZOOM CONTROLS (Bottom Right) ── */}
      <div
        style={{
          position: 'fixed',
          bottom: 20,
          right: 20,
          display: 'flex',
          alignItems: 'center',
          gap: 5,
          background: 'rgba(14, 17, 24, 0.88)',
          border: '1px solid rgba(233, 228, 214, 0.18)',
          borderRadius: 8,
          padding: '4px 8px',
          backdropFilter: 'blur(12px)',
          zIndex: 90,
          boxShadow: '0 4px 18px rgba(0, 0, 0, 0.45)',
        }}
      >
        <button
          onClick={() => setUserZoom((z) => Math.max(0.4, Number((z - 0.08).toFixed(2))))}
          title="Zoom Out"
          style={{
            background: 'none',
            border: 'none',
            color: '#CAD4FF',
            fontSize: 16,
            fontWeight: 800,
            cursor: 'pointer',
            padding: '1px 6px',
            borderRadius: 4,
          }}
        >
          −
        </button>
        <span
          style={{
            fontSize: 10,
            fontFamily: 'monospace',
            fontWeight: 800,
            color: '#E9E4D6',
            minWidth: 42,
            textAlign: 'center',
          }}
        >
          {Math.round(userZoom * 100)}%
        </span>
        <button
          onClick={() => setUserZoom((z) => Math.min(1.8, Number((z + 0.08).toFixed(2))))}
          title="Zoom In"
          style={{
            background: 'none',
            border: 'none',
            color: '#CAD4FF',
            fontSize: 16,
            fontWeight: 800,
            cursor: 'pointer',
            padding: '1px 6px',
            borderRadius: 4,
          }}
        >
          +
        </button>
        <button
          onClick={() => setUserZoom(0.75)}
          title="75% Scale Preset"
          style={{
            background: userZoom === 0.75 ? 'rgba(197, 139, 95, 0.35)' : 'rgba(233, 228, 214, 0.08)',
            border: '1px solid rgba(197, 139, 95, 0.35)',
            color: '#E9E4D6',
            fontSize: 9,
            fontFamily: 'monospace',
            fontWeight: 800,
            cursor: 'pointer',
            padding: '3px 6px',
            borderRadius: 4,
            marginLeft: 2,
          }}
        >
          75%
        </button>
        <button
          onClick={() => setUserZoom(1.0)}
          title="Auto-Fit to Screen"
          style={{
            background: userZoom === 1.0 ? 'rgba(197, 139, 95, 0.3)' : 'rgba(197, 139, 95, 0.14)',
            border: '1px solid rgba(197, 139, 95, 0.4)',
            color: '#E9E4D6',
            fontSize: 9,
            fontFamily: 'monospace',
            fontWeight: 800,
            cursor: 'pointer',
            padding: '3px 7px',
            borderRadius: 4,
            marginLeft: 2,
          }}
        >
          FIT
        </button>
      </div>

      {/* ── FLOATING GLASS INSPECTION DRAWER (Matches Frame 16 & 20) ── */}
      <SkillTreeDrawer node={selectedDrawerNode} onClose={() => setSelectedDrawerNode(null)} />
    </div>
  );
}
