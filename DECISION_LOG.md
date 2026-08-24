# Decision Log

This file records engineering assumptions and trade-offs in chronological order.

---

## Module 0: Requirements Clarification and Assumption Log

### Decision 1: Meaning of "last quarter"

- Ambiguity: The brief does not define whether "last quarter" means a calendar quarter or the trailing 90 days.
- Alternatives considered: Most recently completed calendar quarter; trailing 90 days from the current date.
- Selected decision: Use the most recently completed calendar quarter.
- Rationale: Business reporting usually follows calendar or fiscal periods. Calendar quarter is easier to explain, test, and defend for this assignment.
- Risk or future improvement: A real company may use fiscal quarters. A future version should make quarter rules configurable.

### Decision 2: Meaning of "lowest sale"

- Ambiguity: "Lowest sale" could mean lowest total revenue or lowest units sold.
- Alternatives considered: Lowest total revenue; lowest total quantity sold.
- Selected decision: Use lowest total revenue.
- Rationale: Management sales questions commonly refer to revenue unless units are explicitly requested.
- Risk or future improvement: Future queries should allow users to ask separately for lowest units sold.

### Decision 3: Products with zero sales

- Ambiguity: If a product has zero recorded sales, there is no last customer who bought it.
- Alternatives considered: Include zero-sale products and return no customer; exclude zero-sale products from the purchased-product query.
- Selected decision: Exclude products with zero recorded sales for the "lowest-selling purchased product" query.
- Rationale: The example question asks who last bought the product, so the answer should focus on products with at least one purchase.
- Risk or future improvement: Inventory products with no sales should be handled by a separate product catalog table in a future version.

### Decision 4: Mobile number normalization

- Ambiguity: The brief does not specify mobile number format, country code handling, or uniqueness.
- Alternatives considered: Store raw strings; validate using strict phone-number rules; normalize to digits for sample data.
- Selected decision: Store normalized digit strings and treat mobile numbers as unique in sample data.
- Rationale: This keeps lookups reliable without overcomplicating the first version.
- Risk or future improvement: Production systems should use a dedicated phone-number normalization library and explicit regional rules.

---

## Module 1: Customer Order Items, Star Products & Feedback Intelligence

### Decision 5: Multi-Item Order Tracking
- Ambiguity: Customers may order multiple items under a single order/invoice.
- Selected decision: Maintain normalized line-item rows in `sales` linked by `customer_id` and allow conversational follow-ups (*"What did he order?"*) to query and sum order items.
- Rationale: Enables management to analyze customer basket composition and spend totals.

### Decision 6: Star Product Ranking Metric
- Ambiguity: "Star product" can mean total units sold or total revenue generated.
- Selected decision: Rank by total revenue as primary and unit volume as secondary.
- Rationale: Revenue ranking aligns with management prioritization for high-margin business drivers.

### Decision 7: Feedback & CSAT Schema
- Ambiguity: How to capture customer sentiment and quality feedback.
- Selected decision: Introduced a relational `feedback` table (1-5 star rating and comments) linked to `customer_id` and `product_id`.
- Rationale: Closes the loop between sales performance and customer satisfaction (e.g. diagnosing why underperforming products receive low ratings).


