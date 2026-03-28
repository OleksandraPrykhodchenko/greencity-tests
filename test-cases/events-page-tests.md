## TC-01: Verify that the Events page displays a list of events

**Title:** Display of event cards on the Events page

**Priority:** High

**Preconditions:**
- The user has a stable internet connection
- The browser supports JavaScript
- The user navigates to https://www.greencity.cx.ua/#/greenCity/events

**Test Steps:**

| Step | Action | Data | Expected Result |
|------|--------|------|-----------------|
| 1 | Open the browser and navigate to the Events page | URL: `https://www.greencity.cx.ua/#/greenCity/events` | The Events page loads successfully without errors |
| 2 | Observe the main content area of the page | — | A list/grid of event cards is displayed on the page |
| 3 | Inspect a single event card | — | Each card contains: event title, date, location, and a brief description or image |
| 4 | Scroll down the page | — | More event cards are visible (pagination or lazy loading works correctly) |

---

## TC-02: Verify filtering events by type or category

**Title:** Filtering events using the filter/search controls

**Priority:** Medium

**Preconditions:**
- The user has a stable internet connection
- The user is on the Events page: https://www.greencity.cx.ua/#/greenCity/events
- At least two different event types/categories exist on the page

**Test Steps:**

| Step | Action | Data | Expected Result |
|------|--------|------|-----------------|
| 1 | Navigate to the Events page | URL: `https://www.greencity.cx.ua/#/greenCity/events` | Page loads and displays a list of events |
| 2 | Locate the filter or category control at the top of the page | — | Filter options (e.g., by type, date, or tag) are visible and clickable |
| 3 | Select one specific filter option (e.g., "Online" or a specific event type) | Filter value: any available option | The page updates and displays only events matching the selected filter |
| 4 | Verify no events from other categories are shown | — | All displayed cards correspond to the selected filter; no irrelevant events appear |
| 5 | Reset the filter (click "All" or clear the selection) | — | The full list of events is restored |

---

## TC-03: Verify that an authorized user can create a new event

**Title:** Creating a new event as an authorized user

**Priority:** High

**Preconditions:**
- The user has a registered and confirmed account on GreenCity
- The user is logged in to the platform
- The user is on the Events page: https://www.greencity.cx.ua/#/greenCity/events

**Test Steps:**

| Step | Action | Data | Expected Result |
|------|--------|------|-----------------|
| 1 | Navigate to the Events page | URL: `https://www.greencity.cx.ua/#/greenCity/events` | Page loads; a "Create Event" or "+" button is visible for authorized users |
| 2 | Click the "Create Event" button | — | A form or modal for creating a new event opens |
| 3 | Fill in the event title | Title: `Test Eco Cleanup Event` | The title field accepts the input |
| 4 | Fill in the event date and time | Date: any future date, e.g., `2026-04-15`, Time: `10:00` | Date and time fields accept the input |
| 5 | Fill in the event location/address | Location: `Lviv, Rynok Square` | The location field accepts the input |
| 6 | Add a short description | Description: `A community cleanup event in the city center.` | The description field accepts the text |
| 7 | Click the "Save" or "Submit" button | — | The form is submitted; the new event appears in the events list on the page |
| 8 | Find the newly created event in the list | Event title: `Test Eco Cleanup Event` | The event card is displayed with correct title, date, and location |
