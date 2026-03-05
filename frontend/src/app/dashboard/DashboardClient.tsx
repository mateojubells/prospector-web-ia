"use client";

import { useState } from "react";
import ProspectingForm from "./components/ProspectingForm";
import ProspectsTable from "./components/ProspectsTable";
import type { ProspectResponse } from "@/types/prospect";

interface Props {
  initialProspects: ProspectResponse[];
}

export default function DashboardClient({ initialProspects }: Props) {
  const [refreshKey, setRefreshKey] = useState(0);

  function handleProspectingComplete() {
    setRefreshKey((k) => k + 1);
  }

  return (
    <>
      <ProspectingForm onComplete={handleProspectingComplete} />
      <ProspectsTable
        initialData={initialProspects}
        refreshKey={refreshKey}
      />
    </>
  );
}
