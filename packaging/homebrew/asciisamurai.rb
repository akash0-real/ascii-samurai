class Asciisamurai < Formula
  desc "Cinematic terminal ASCII samurai duel animation for Linux and macOS"
  homepage "https://github.com/akash0-real/ascii-samurai"
  url "https://github.com/akash0-real/ascii-samurai/archive/refs/tags/v1.0.1.tar.gz" # x-release-please-version
  license "MIT"
  head "https://github.com/akash0-real/ascii-samurai.git", branch: "main"

  depends_on "python@3.12"

  def install
    libexec.install "src/asciisamurai"
    (bin/"asciisamurai").write <<~EOS
      #!/usr/bin/env python3
      import sys
      sys.path.insert(0, "#{libexec}")
      from asciisamurai.cli import main
      sys.exit(main())
    EOS
    chmod 0755, bin/"asciisamurai"
  end

  test do
    assert_match "asciisamurai", shell_output("#{bin}/asciisamurai --version")
  end
end
