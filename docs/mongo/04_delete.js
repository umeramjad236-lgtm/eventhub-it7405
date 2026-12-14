// ---------------------------------------------------------------------------
// Task 2 - DELETE.   mongosh --file docs/mongo/04_delete.js
// ---------------------------------------------------------------------------
const lab = db.getSiblingDB("eventhub_lab");

print("Before:", lab.events_event.countDocuments(), "events,", lab.events_registration.countDocuments(), "registrations");

print("\n1) deleteOne - remove a single event");
printjson(lab.events_event.deleteOne({ title: "Open Mic Evening" }));

print("\n2) deleteMany - remove all cancelled registrations (none yet, so insert one first)");
lab.events_registration.insertOne({
  event_id: ObjectId("66a000000000000000000102"), user_id: ObjectId("66a000000000000000000003"),
  attendee: { full_name: "Temp User", email: "temp@example.com", phone: "" },
  tickets: 1, status: "cancelled", created_at: new Date(), updated_at: new Date()
});
printjson(lab.events_registration.deleteMany({ status: "cancelled" }));

print("\n3) Manual cascade - MongoDB has no foreign keys, so delete an event's registrations first");
const target = lab.events_event.findOne({ title: "Sunrise 10K Fun Run" });
printjson(lab.events_registration.deleteMany({ event_id: target._id }));
printjson(lab.events_event.deleteOne({ _id: target._id }));
// (Django's on_delete=CASCADE performs exactly these two steps for us.)

print("\nAfter:", lab.events_event.countDocuments(), "events,", lab.events_registration.countDocuments(), "registrations");
