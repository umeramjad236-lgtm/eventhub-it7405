// ---------------------------------------------------------------------------
// Task 2 - CREATE.   Run with:  mongosh --file docs/mongo/01_create_and_insert.js
// Uses a separate lab database (eventhub_lab) so the Django data stays clean.
// Collection names mirror what Django creates: <app>_<model> -> events_event.
// ---------------------------------------------------------------------------
const lab = db.getSiblingDB("eventhub_lab");
lab.dropDatabase();                       // start from a clean slate

// Collections are created implicitly on first insert; explicit creation shown here.
lab.createCollection("events_event");
lab.createCollection("events_registration");

// Fixed ObjectIds so documents can reference each other (data modelling by reference).
const organiserId = ObjectId("66a000000000000000000001");
const eventPython = ObjectId("66a000000000000000000101");
const eventPitch  = ObjectId("66a000000000000000000102");

// --- insertOne --------------------------------------------------------------
printjson(lab.events_event.insertOne({
  _id: eventPython,
  title: "Python for Data Analysis Workshop",
  description: "Hands-on introduction to pandas and plotting.",
  category: "technology",
  venue: "Bahrain Polytechnic",
  city: "Isa Town",
  start_datetime: ISODate("2026-12-20T09:00:00Z"),
  end_datetime:   ISODate("2026-12-20T12:00:00Z"),
  capacity: 40,                                  // Int32
  price: NumberDecimal("0.00"),                  // Decimal128 (exact money values)
  tags: ["python", "data", "workshop"],          // Array of strings
  requires_approval: false,                      // Boolean
  status: "published",
  organiser_id: organiserId,                     // reference to the user document
  created_at: new Date()                         // Date
}));

// --- insertMany -------------------------------------------------------------
printjson(lab.events_event.insertMany([
  {
    _id: eventPitch,
    title: "Startup Pitch Night", description: "Ten founders, five minutes each.",
    category: "business", venue: "Bahrain Bay Hub", city: "Manama",
    start_datetime: ISODate("2026-12-23T16:00:00Z"), end_datetime: ISODate("2026-12-23T18:00:00Z"),
    capacity: 120, price: NumberDecimal("5.000"), tags: ["startup", "networking"],
    requires_approval: true, status: "published", organiser_id: organiserId, created_at: new Date()
  },
  {
    title: "Sunrise 10K Fun Run", description: "Community run along the circuit.",
    category: "sports", venue: "Bahrain International Circuit", city: "Sakhir",
    start_datetime: ISODate("2026-12-27T03:00:00Z"), end_datetime: ISODate("2026-12-27T06:00:00Z"),
    capacity: 300, price: NumberDecimal("3.000"), tags: ["running", "health"],
    requires_approval: false, status: "published", organiser_id: organiserId, created_at: new Date()
  },
  {
    title: "Draft: Winter Gala", description: "Not yet announced.",
    category: "social", venue: "TBC", city: "Manama",
    start_datetime: ISODate("2027-01-15T18:00:00Z"), end_datetime: ISODate("2027-01-15T22:00:00Z"),
    capacity: 200, price: NumberDecimal("20.000"), tags: ["gala"],
    requires_approval: true, status: "draft", organiser_id: organiserId, created_at: new Date()
  }
]));

// Registrations: 'attendee' is an EMBEDDED document, 'event_id' a REFERENCE.
printjson(lab.events_registration.insertMany([
  {
    event_id: eventPython, user_id: ObjectId("66a000000000000000000002"),
    attendee: { full_name: "Sara Hassan", email: "sara@example.com", phone: "+97339001234" },
    tickets: 2, status: "confirmed", created_at: new Date(), updated_at: new Date()
  },
  {
    event_id: eventPython, user_id: ObjectId("66a000000000000000000003"),
    attendee: { full_name: "Ahmed Ali", email: "ahmed@example.com", phone: "" },
    tickets: 1, status: "confirmed", created_at: new Date(), updated_at: new Date()
  },
  {
    event_id: eventPitch, user_id: ObjectId("66a000000000000000000002"),
    attendee: { full_name: "Sara Hassan", email: "sara@example.com", phone: "+97339001234" },
    tickets: 1, status: "pending", created_at: new Date(), updated_at: new Date()
  }
]));

print("Events:", lab.events_event.countDocuments(), " Registrations:", lab.events_registration.countDocuments());
