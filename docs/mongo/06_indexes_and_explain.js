// ---------------------------------------------------------------------------
// Task 2 - INDEXES and QUERY DIAGNOSIS with explain("executionStats").
//   mongosh --file docs/mongo/06_indexes_and_explain.js    (after 05_bulk_seed.js)
//
// Two representative queries taken from the application:
//   Q1  home page   : published events of one category, soonest first
//   Q2  organiser   : confirmed registrations of one event
// Each is explained BEFORE and AFTER creating a supporting index.
// ---------------------------------------------------------------------------
const lab = db.getSiblingDB("eventhub_lab");

// Collapse the (long) explain output into the numbers the report discusses.
function summarise(label, exp) {
  const s = exp.executionStats;
  // walk down the winning plan to list stage names, e.g. LIMIT > FETCH > IXSCAN
  const stages = [];
  let node = exp.queryPlanner.winningPlan;
  while (node) { stages.push(node.stage); node = node.inputStage || (node.inputStages && node.inputStages[0]); }
  print("\n--- " + label + " ---");
  printjson({
    winningPlan: stages.join(" > "),
    indexName: (function f(n) { return n ? (n.indexName || f(n.inputStage)) : undefined; })(exp.queryPlanner.winningPlan),
    nReturned: s.nReturned,
    totalKeysExamined: s.totalKeysExamined,
    totalDocsExamined: s.totalDocsExamined,
    executionTimeMillis: s.executionTimeMillis
  });
}

// Make sure only the default _id index exists before measuring.
lab.events_event.dropIndexes();
lab.events_registration.dropIndexes();

const someEvent = lab.events_registration.findOne().event_id;

// ===== Query 1 =============================================================
const q1 = () => lab.events_event
  .find({ status: "published", category: "technology" })
  .sort({ start_datetime: 1 });

print("=========== QUERY 1: events_event.find({status:'published', category:'technology'}).sort({start_datetime:1})");
printjson(q1().explain("executionStats"));           // full output for the screenshot
summarise("Q1 BEFORE index (expect COLLSCAN + in-memory SORT)", q1().explain("executionStats"));

// Compound index, ordered Equality -> Equality -> Sort (the ESR rule).
print("\nCreating index:", lab.events_event.createIndex(
  { status: 1, category: 1, start_datetime: 1 }, { name: "event_status_cat_start_idx" }));

printjson(q1().explain("executionStats"));
summarise("Q1 AFTER index (expect IXSCAN, no SORT stage)", q1().explain("executionStats"));

// ===== Query 2 =============================================================
const q2 = () => lab.events_registration.find({ event_id: someEvent, status: "confirmed" });

print("\n=========== QUERY 2: events_registration.find({event_id: <id>, status:'confirmed'})");
printjson(q2().explain("executionStats"));
summarise("Q2 BEFORE index (expect COLLSCAN over 100,000 docs)", q2().explain("executionStats"));

print("\nCreating index:", lab.events_registration.createIndex(
  { event_id: 1, status: 1 }, { name: "reg_event_status_idx" }));

printjson(q2().explain("executionStats"));
summarise("Q2 AFTER index (expect IXSCAN + FETCH, docsExamined == nReturned)", q2().explain("executionStats"));

print("\nIndexes now present:");
printjson(lab.events_event.getIndexes());
printjson(lab.events_registration.getIndexes());
