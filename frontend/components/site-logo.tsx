import Image from "next/image";

export function SiteLogo() {
  return (
    <span className="nsa-logo" aria-hidden="true">
      <Image alt="" height={46} src="/logo.svg" width={46} />
    </span>
  );
}
