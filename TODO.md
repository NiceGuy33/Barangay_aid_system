# BarangayAIdSystem - TODO

## Completed
- [x] Created Django project + app `core`
- [x] Added models: `Resident`, `IDRequest`
- [x] Admin registration for both models
- [x] Fixed `ModuleNotFoundError: core` by updating `barangayaidsystem/manage.py` to insert project root into `sys.path`
- [x] Migrations + migrate run successfully
- [x] Implemented auth UI + pages:
  - [x] Sign up
  - [x] Log in
  - [x] Log out
- [x] Implemented basic app pages similar to GitHub flow (dashboard + resource pages):
  - [x] Dashboard
  - [x] Add Resident
  - [x] Resident detail + create ID request

## Next (recommended)
- [ ] Improve HTML styling (templates, CSS)
- [ ] Add edit/delete for Resident and IDRequest
- [ ] Add request workflow transitions (approve/reject/issue) with permissions
- [ ] Ensure unique request_code generation strategy
- [ ] Add tests


