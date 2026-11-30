CREATE TABLE IF NOT EXISTS public.ax_warranty_work_order_import_issues (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_name text NOT NULL,
  source_sha256 text NOT NULL,
  source_row_number integer NOT NULL,
  issue_code text NOT NULL,
  issue_note text,
  raw_source_line text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE(source_sha256, source_row_number)
);
ALTER TABLE public.ax_warranty_work_order_import_issues ENABLE ROW LEVEL SECURITY;
DO $$ BEGIN
  CREATE POLICY ax_wo_import_issues_read_authenticated
    ON public.ax_warranty_work_order_import_issues
    FOR SELECT TO authenticated USING (true);
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

-- REDACTED (P0 Security Containment): Raw operational Dynamics AX source lines
-- containing customer names, ERP account codes, PIC full name, landline, and
-- personal mobile phone numbers were removed from this public repository file.
-- Table DDL and RLS policy above remain untouched.