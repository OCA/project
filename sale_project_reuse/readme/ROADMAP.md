- The project is only taken back on a change of the customer in the form of
  the quotation. A quotation whose customer is changed by an import, a
  server action or an external call keeps the project it has: check the
  *Project* of such a quotation before confirming it.
- The *Reuse Project* of a customer is shared by all companies, it is not
  stored per company. A sales order of another company than the one of the
  project reuses that project too and creates its tasks in it. In a
  multi-company database, check the *Project* of the quotation before
  confirming it, or choose another project by hand.
- Quotations of a customer without *Reuse Project* which are confirmed
  together each generate a project. Only the first one is stored on the
  customer.
