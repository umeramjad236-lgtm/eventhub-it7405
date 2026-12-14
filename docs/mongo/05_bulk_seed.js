// ---------------------------------------------------------------------------
// Task 2 - BULK DATA for index / explain() experiments.
//   mongosh --file docs/mongo/05_bulk_seed.js
// Creates 5,000 events and 100,000 registrations in eventhub_lab (replaces the
// small sample data from 01_create_and_insert.js). Takes roughly 10-30 seconds.
// ---------------------------------------------------------------------------
const lab = db.getSiblingDB("eventhub_lab");
lab.events_event.drop();
lab.events_registration.drop();

const categories = ["technology", "business", "arts", "sports", "education", "social"];
const statuses   = ["published", "published", "published", "draft", "cancelled"];
const cities     = ["Manama", "Muharraq", "Riffa", "Isa Town", "Sakhir"];
const regStatus  = ["confirmed", "confirmed", "pending", "cancelled"];
const organiserId = ObjectId("66a000000000000000000001");
const base = new Date("2026-12-01T00:00:00Z").getTime();
const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];

const eventIds = [];
let batch = [];
for (let i = 0; i < 5000; i++) {
  const id = new ObjectId();
  eventIds.push(id);
  const start = new Date(base + Math.floor(Math.random() * 365) * 86400000);
  batch.push({
    _id: id, title: "Event " + i, description: "Generated event number " + i,
    category: pick(categories), venue: "Venue " + (i % 50), city: pick(cities),
    start_datetime: start, end_datetime: new Date(start.getTime() + 7200000),
    capacity: 20 + (i % 300), price: NumberDecimal((i % 10).toString() + ".000"),
    tags: ["tag" + (i % 20)], requires_approval: i % 3 === 0,
    status: pick(statuses), organiser_id: organiserId, created_at: new Date()
  });
  if (batch.length === 1000) { lab.events_event.insertMany(batch); batch = []; }
}
if (batch.length) lab.events_event.insertMany(batch);

batch = [];
for (let i = 0; i < 100000; i++) {
  batch.push({
    event_id: pick(eventIds), user_id: new ObjectId(),
    attendee: { full_name: "Attendee " + i, email: "user" + i + "@example.com", phone: "" },
    tickets: 1 + (i % 4), status: pick(regStatus),
    created_at: new Date(base + Math.floor(Math.random() * 30) * 86400000), updated_at: new Date()
  });
  if (batch.length === 5000) { lab.events_registration.insertMany(batch); batch = []; }
}
if (batch.length) lab.events_registration.insertMany(batch);

print("Events:", lab.events_event.countDocuments(), " Registrations:", lab.events_registration.countDocuments());
