// ---------------------------------------------------------------------------
// Task 2 - UPDATE and REPLACE.   mongosh --file docs/mongo/03_update.js
// ---------------------------------------------------------------------------
const lab = db.getSiblingDB("eventhub_lab");

print("\n1) updateOne - change the venue of a single event ($set)");
printjson(lab.events_event.updateOne(
  { title: "Python for Data Analysis Workshop" },
  { $set: { venue: "Bahrain Polytechnic - Lab 3" } }
));

print("\n2) updateOne - increase capacity ($inc) and add a tag ($addToSet)");
printjson(lab.events_event.updateOne(
  { title: "Python for Data Analysis Workshop" },
  { $inc: { capacity: 10 }, $addToSet: { tags: "beginners" } }
));

print("\n3) updateMany - approve every pending registration");
printjson(lab.events_registration.updateMany(
  { status: "pending" },
  { $set: { status: "confirmed", updated_at: new Date() } }
));

print("\n4) updateMany - give a 10% discount to all published business events");
printjson(lab.events_event.updateMany(
  { category: "business", status: "published" },
  [{ $set: { price: { $round: [{ $multiply: ["$price", NumberDecimal("0.9")] }, 3] } } }]  // pipeline update
));

print("\n5) Update an embedded field (dot notation)");
printjson(lab.events_registration.updateOne(
  { "attendee.email": "ahmed@example.com" },
  { $set: { "attendee.phone": "+97336005678" } }
));

print("\n6) replaceOne - replace the whole draft event with a new document");
printjson(lab.events_event.replaceOne(
  { title: "Draft: Winter Gala" },
  {
    title: "Winter Gala 2027", description: "Black-tie fundraising dinner.",
    category: "social", venue: "Gulf Hotel", city: "Manama",
    start_datetime: ISODate("2027-01-15T18:00:00Z"), end_datetime: ISODate("2027-01-15T22:00:00Z"),
    capacity: 220, price: NumberDecimal("25.000"), tags: ["gala", "charity"],
    requires_approval: true, status: "published",
    organiser_id: ObjectId("66a000000000000000000001"), created_at: new Date()
  }
));

print("\n7) upsert - create the document if it does not exist");
printjson(lab.events_event.updateOne(
  { title: "Open Mic Evening" },
  { $setOnInsert: { category: "arts", venue: "Cafe Lilou", city: "Manama", capacity: 50,
                    price: NumberDecimal("0.00"), tags: ["music"], status: "published",
                    start_datetime: ISODate("2026-12-30T17:00:00Z"), end_datetime: ISODate("2026-12-30T19:00:00Z"),
                    requires_approval: false, description: "Bring an instrument or just listen.",
                    organiser_id: ObjectId("66a000000000000000000001"), created_at: new Date() } },
  { upsert: true }
));
