// ---------------------------------------------------------------------------
// Task 2 - READ.   Run after 01_create_and_insert.js
//   mongosh --file docs/mongo/02_read.js
// ---------------------------------------------------------------------------
const lab = db.getSiblingDB("eventhub_lab");

print("\n1) Equality match");
printjson(lab.events_event.find({ category: "technology" }).toArray());

print("\n2) Field selection (projection) - only title, city and start date, hide _id");
printjson(lab.events_event.find({ status: "published" }, { title: 1, city: 1, start_datetime: 1, _id: 0 }).toArray());

print("\n3) Comparison operator - capacity >= 100, sorted by capacity descending");
printjson(lab.events_event.find({ capacity: { $gte: 100 } }, { title: 1, capacity: 1, _id: 0 }).sort({ capacity: -1 }).toArray());

print("\n4) $in operator - business or sports events");
printjson(lab.events_event.find({ category: { $in: ["business", "sports"] } }, { title: 1, category: 1, _id: 0 }).toArray());

print("\n5) Array query - events tagged 'python'");
printjson(lab.events_event.find({ tags: "python" }, { title: 1, tags: 1, _id: 0 }).toArray());

print("\n6) Embedded-document query (dot notation) - registrations by e-mail");
printjson(lab.events_registration.find({ "attendee.email": "sara@example.com" }, { "attendee.full_name": 1, tickets: 1, status: 1, _id: 0 }).toArray());

print("\n7) Logical operators - published AND free AND (technology OR social)");
printjson(lab.events_event.find({
  status: "published",
  price: NumberDecimal("0.00"),
  $or: [{ category: "technology" }, { category: "social" }]
}, { title: 1, _id: 0 }).toArray());

print("\n8) Count and limit");
print("Confirmed registrations:", lab.events_registration.countDocuments({ status: "confirmed" }));
printjson(lab.events_event.find({}, { title: 1, _id: 0 }).sort({ start_datetime: 1 }).limit(2).toArray());

print("\n9) Aggregation - seats taken per event (referencing + $lookup)");
printjson(lab.events_registration.aggregate([
  { $match: { status: { $in: ["pending", "confirmed"] } } },
  { $group: { _id: "$event_id", seats_taken: { $sum: "$tickets" } } },
  { $lookup: { from: "events_event", localField: "_id", foreignField: "_id", as: "event" } },
  { $unwind: "$event" },
  { $project: { _id: 0, title: "$event.title", capacity: "$event.capacity", seats_taken: 1 } }
]).toArray());
