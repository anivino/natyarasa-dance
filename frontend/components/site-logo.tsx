import Image from "next/image";

// The dancer mark on its ivory disc. `unoptimized` serves /logo.png as it is: the image
// generator only prepares the photographs, and would otherwise look for a JPEG copy.
export function SiteLogo() {
  return (
    <span className="nsa-logo" aria-hidden="true">
      <Image alt="" height={46} src="/logo.png" unoptimized width={46} />
    </span>
  );
}
